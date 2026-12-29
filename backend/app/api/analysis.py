"""Lead Analysis API. Fit is computed in code. AI sections come from the grounded gateway."""

from datetime import UTC, datetime

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.ai.gateway import AiUnavailable, OpenAiClient, build_payload
from app.api.leads import _auth, _session
from app.integrations.playclay_activities import ActivitiesUnavailable
from app.integrations.playclay_leads import LeadNotFound, LeadsUnavailable, TokenRejected
from app.rules.engine import RULES_VERSION, assess_fit, assess_snapshot

router = APIRouter()


class NextActionDecision(BaseModel):
    decision: str = ""


def _ai_client(request: Request) -> OpenAiClient:
    return request.app.state.ai_client


def _empty_ai(message: str) -> dict:
    return {
        "summary": {"error": message, "statements": []},
        "risks": {"error": message, "statements": []},
        "nextBestAction": {"error": message, "action": None, "decision": None},
    }


@router.get("/leads/{lead_id}/analysis")
def get_analysis(lead_id: str, request: Request) -> JSONResponse:
    session = _session(request)
    if isinstance(session, JSONResponse):
        return session
    session_id, record = session
    try:
        lead = request.app.state.leads_client.get_lead(
            record["playClayToken"],
            record["organizationId"],
            lead_id,
        )
        activity_error = None
        activities: list = []
        try:
            page = request.app.state.activities_client.list_activities(
                record["playClayToken"],
                record["organizationId"],
                lead_id,
            )
            activities = page.get("activities") or []
        except ActivitiesUnavailable:
            activity_error = "Activity could not be loaded"
    except TokenRejected:
        _auth(request).clear_session(session_id)
        return JSONResponse(status_code=401, content={"detail": "Not signed in"})
    except LeadNotFound:
        return JSONResponse(status_code=404, content={"detail": "The lead is not available"})
    except LeadsUnavailable:
        return JSONResponse(status_code=502, content={"detail": "Lead could not be loaded"})

    cached = (record.get("cache") or {}).get(lead_id)
    if isinstance(cached, dict) and cached.get("ai"):
        ai_sections = cached["ai"]
    else:
        try:
            generated = _ai_client(request).generate(
                build_payload(lead, activities, activities_loaded=activity_error is None)
            )
            ai_sections = {
                "summary": {"error": None, "statements": generated["summary"]},
                "risks": {"error": None, "statements": generated["risks"]},
                "nextBestAction": {
                    "error": None,
                    "action": generated["nextBestAction"],
                    "decision": None,
                },
            }
        except AiUnavailable:
            ai_sections = _empty_ai("Analysis could not be generated")
        else:
            cache = dict(record.get("cache") or {})
            cache[lead_id] = {"ai": ai_sections}
            record["cache"] = cache
            request.app.state.session_store.put(session_id, record)

    decisions = record.get("decisions") or []
    decision = next((item for item in decisions if item.get("leadId") == lead_id), None)
    if decision and ai_sections["nextBestAction"].get("action"):
        ai_sections = {
            **ai_sections,
            "nextBestAction": {
                **ai_sections["nextBestAction"],
                "decision": decision.get("decision"),
            },
        }

    return JSONResponse(
        status_code=200,
        content={
            "leadId": lead_id,
            "rulesVersion": RULES_VERSION,
            "model": getattr(_ai_client(request), "_model", None),
            "computedAt": datetime.now(UTC).isoformat(),
            "lead": {
                "id": lead.get("id"),
                "name": lead.get("name"),
                "company": lead.get("company"),
                "status": lead.get("status"),
                "title": lead.get("title"),
                "industry": lead.get("industry"),
                "owner": lead.get("owner"),
                "source": lead.get("source"),
                "rating": lead.get("rating"),
            },
            "snapshot": assess_snapshot(lead),
            "fit": assess_fit(lead),
            "activity": {
                "noActivity": activity_error is None and len(activities) == 0,
                "error": activity_error,
                "activities": activities,
            },
            "aiSummary": ai_sections["summary"],
            "risks": ai_sections["risks"],
            "nextBestAction": ai_sections["nextBestAction"],
        },
    )


@router.post("/leads/{lead_id}/analysis/next-action")
def record_next_action(lead_id: str, payload: NextActionDecision, request: Request) -> JSONResponse:
    session = _session(request)
    if isinstance(session, JSONResponse):
        return session
    session_id, record = session
    decision = payload.decision.strip().lower()
    if decision not in {"accept", "dismiss"}:
        return JSONResponse(status_code=400, content={"detail": "Choose Accept or Dismiss"})
    cached = (record.get("cache") or {}).get(lead_id) or {}
    action = ((cached.get("ai") or {}).get("nextBestAction") or {}).get("action")
    if not action:
        return JSONResponse(status_code=404, content={"detail": "The lead is not available"})
    try:
        decisions = [
            item for item in record.get("decisions") or [] if item.get("leadId") != lead_id
        ]
        decisions.append(
            {
                "leadId": lead_id,
                "repRef": record.get("repRef"),
                "actionId": action.get("actionId"),
                "decision": "Accepted" if decision == "accept" else "Dismissed",
                "recordedAt": datetime.now(UTC).isoformat(),
            }
        )
        record["decisions"] = decisions
        request.app.state.session_store.put(session_id, record)
    except Exception:
        return JSONResponse(
            status_code=500,
            content={"detail": "The decision was not saved"},
        )
    return JSONResponse(
        status_code=200,
        content={"decision": "Accepted" if decision == "accept" else "Dismissed"},
    )

"""Leads list, lead details and activity APIs. The PlayClay token stays on the server."""

from fastapi import APIRouter, Query, Request
from fastapi.responses import JSONResponse

from app.api.session import SESSION_COOKIE
from app.integrations.playclay_activities import ActivitiesUnavailable
from app.integrations.playclay_leads import LeadNotFound, LeadsUnavailable, TokenRejected
from app.services.auth import AuthService

router = APIRouter()


def _auth(request: Request) -> AuthService:
    return request.app.state.auth_service


def _session(request: Request) -> tuple[str, dict] | JSONResponse:
    session_id = request.cookies.get(SESSION_COOKIE)
    record = _auth(request).read_session(session_id)
    if record is None:
        return JSONResponse(status_code=401, content={"detail": "Not signed in"})
    token = record.get("playClayToken")
    org_id = record.get("organizationId")
    if not isinstance(token, str) or not token or not isinstance(org_id, str) or not org_id:
        _auth(request).clear_session(session_id)
        return JSONResponse(status_code=401, content={"detail": "Not signed in"})
    return session_id or "", record


@router.get("/leads")
def list_leads(
    request: Request,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=30, ge=1, le=100),
) -> JSONResponse:
    session = _session(request)
    if isinstance(session, JSONResponse):
        return session
    session_id, record = session
    try:
        page = request.app.state.leads_client.list_leads(
            record["playClayToken"],
            record["organizationId"],
            offset,
            limit,
        )
    except TokenRejected:
        _auth(request).clear_session(session_id)
        return JSONResponse(status_code=401, content={"detail": "Not signed in"})
    except LeadsUnavailable:
        return JSONResponse(status_code=502, content={"detail": "Leads could not be loaded"})
    return JSONResponse(status_code=200, content=page)


@router.get("/leads/{lead_id}")
def get_lead(lead_id: str, request: Request) -> JSONResponse:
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
    except TokenRejected:
        _auth(request).clear_session(session_id)
        return JSONResponse(status_code=401, content={"detail": "Not signed in"})
    except LeadNotFound:
        return JSONResponse(status_code=404, content={"detail": "The lead is not available"})
    except LeadsUnavailable:
        return JSONResponse(status_code=502, content={"detail": "Lead could not be loaded"})
    return JSONResponse(status_code=200, content=lead)


@router.get("/leads/{lead_id}/activities")
def list_activities(lead_id: str, request: Request) -> JSONResponse:
    session = _session(request)
    if isinstance(session, JSONResponse):
        return session
    session_id, record = session
    try:
        request.app.state.leads_client.get_lead(
            record["playClayToken"],
            record["organizationId"],
            lead_id,
        )
        page = request.app.state.activities_client.list_activities(
            record["playClayToken"],
            record["organizationId"],
            lead_id,
        )
    except TokenRejected:
        _auth(request).clear_session(session_id)
        return JSONResponse(status_code=401, content={"detail": "Not signed in"})
    except LeadNotFound:
        return JSONResponse(status_code=404, content={"detail": "The lead is not available"})
    except LeadsUnavailable:
        return JSONResponse(status_code=502, content={"detail": "Lead could not be loaded"})
    except ActivitiesUnavailable:
        return JSONResponse(status_code=502, content={"detail": "Activity could not be loaded"})
    return JSONResponse(status_code=200, content=page)

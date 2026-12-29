from datetime import UTC, datetime, timedelta

import httpx
from app.ai.gateway import AiUnavailable
from app.integrations.playclay_activities import PlayClayActivitiesClient
from app.integrations.playclay_auth import PlayClayAuthClient
from app.integrations.playclay_leads import PlayClayLeadsClient
from app.main import create_app
from app.store.session_store import SessionStore
from fastapi.testclient import TestClient

SYNTHETIC_TOKEN = "synthetic-cognito-token"
SYNTHETIC_ORG = "org-synthetic"
SESSION_ID = "session-analysis"
LEAD_ID = "lead-complete"


def _lead(**overrides) -> dict:
    record = {
        "_id": LEAD_ID,
        "lead_name": "Rep Lead",
        "company": "Example Co",
        "email": "lead.one@example.test",
        "enquiry_source": "Webinar",
        "lead_status": "Working",
        "industry": "Manufacturing",
        "title": "Sales Manager",
        "rating": "",
        "owner": [{"owner_name": "Rep One"}],
        "created_date": "2026-12-15T15:18:33.597Z",
        "is_deleted": False,
    }
    record.update(overrides)
    return record


class _StubAi:
    def __init__(self) -> None:
        self.calls = 0
        self._model = "gpt-5.1"

    def generate(self, payload: dict) -> dict:
        self.calls += 1
        self.payload = payload
        encoded = str(payload)
        assert "lead.one@example.test" not in encoded
        assert "Rep Lead" not in encoded
        return {
            "summary": [{"text": "Status is Working.", "sourceIds": ["field:status"]}],
            "risks": [{"text": "Rating is missing.", "sourceIds": ["field:rating"]}],
            "nextBestAction": {
                "actionId": "call_first_contact",
                "label": "Call the lead for first contact",
                "reason": "Status is Working.",
                "sourceIds": ["field:status"],
            },
        }


class _FailingAi:
    _model = "gpt-5.1"

    def generate(self, payload: dict) -> dict:
        raise AiUnavailable("OpenAI could not be reached")


def _client(
    lead_record: dict | None = None,
    activities: list | None = None,
    ai_client: object | None = None,
    lead_status: int = 200,
    activity_status: int = 200,
) -> TestClient:
    store = SessionStore()
    store.put(
        SESSION_ID,
        {
            "playClayToken": SYNTHETIC_TOKEN,
            "repRef": "1001",
            "organizationId": SYNTHETIC_ORG,
            "expiresAt": (datetime.now(UTC) + timedelta(minutes=30)).isoformat(),
            "cache": {},
            "decisions": [],
            "flags": [],
            "audit": [],
        },
    )

    def lead_handler(request: httpx.Request) -> httpx.Response:
        if lead_status != 200:
            return httpx.Response(lead_status)
        records = [] if lead_record is None else [lead_record]
        return httpx.Response(200, json={"statusCode": 1000, "records": records})

    def activity_handler(request: httpx.Request) -> httpx.Response:
        if activity_status != 200:
            return httpx.Response(activity_status)
        return httpx.Response(
            200,
            json={"statusCode": 1000, "records": activities or [], "total": len(activities or [])},
        )

    app = create_app(
        session_store=store,
        auth_client=PlayClayAuthClient(
            transport=httpx.MockTransport(lambda request: httpx.Response(500))
        ),
        leads_client=PlayClayLeadsClient(transport=httpx.MockTransport(lead_handler)),
        activities_client=PlayClayActivitiesClient(
            path="/dev/playclay/activity",
            transport=httpx.MockTransport(activity_handler),
        ),
        ai_client=ai_client or _StubAi(),
    )
    client = TestClient(app)
    client.cookies.set("session_id", SESSION_ID)
    return client


def test_r2_ac1_analysis_returns_fit_from_rules_version() -> None:
    response = _client(_lead()).get(f"/api/leads/{LEAD_ID}/analysis")
    assert response.status_code == 200
    body = response.json()
    assert body["rulesVersion"] == "v1.0"
    assert body["fit"]["score"] == 73.5
    assert body["fit"]["label"] == "Strong fit"
    assert SYNTHETIC_TOKEN not in response.text


def test_r3b_analysis_snapshot_names_missing_rating() -> None:
    response = _client(_lead()).get(f"/api/leads/{LEAD_ID}/analysis")
    snapshot = response.json()["snapshot"]
    assert snapshot["completenessPercent"] == 80
    assert snapshot["missingFields"] == ["Rating"]


def test_r3a_ac1_analysis_marks_no_activity() -> None:
    response = _client(_lead(), []).get(f"/api/leads/{LEAD_ID}/analysis")
    assert response.json()["activity"]["noActivity"] is True


def test_r1_ac3_missing_lead_analysis_returns_404() -> None:
    response = _client(None).get(f"/api/leads/{LEAD_ID}/analysis")
    assert response.status_code == 404
    assert response.json()["detail"] == "The lead is not available"
    assert "Strong fit" not in response.text


def test_unsigned_analysis_returns_401() -> None:
    client = _client(_lead())
    client.cookies.clear()
    response = client.get(f"/api/leads/{LEAD_ID}/analysis")
    assert response.status_code == 401


def test_r5_analysis_returns_grounded_ai_sections() -> None:
    response = _client(_lead()).get(f"/api/leads/{LEAD_ID}/analysis")
    body = response.json()
    assert body["aiSummary"]["statements"][0]["sourceIds"] == ["field:status"]
    assert body["risks"]["statements"][0]["text"] == "Rating is missing."
    assert body["nextBestAction"]["action"]["actionId"] == "call_first_contact"
    assert body["model"] == "gpt-5.1"


def test_ai_failure_keeps_fit_and_reports_generation_error() -> None:
    response = _client(_lead(), ai_client=_FailingAi()).get(f"/api/leads/{LEAD_ID}/analysis")
    body = response.json()
    assert response.status_code == 200
    assert body["fit"]["label"] == "Strong fit"
    assert body["aiSummary"]["error"] == "Analysis could not be generated"
    assert body["nextBestAction"]["action"] is None


def test_analysis_reuses_cached_ai_result() -> None:
    stub = _StubAi()
    client = _client(_lead(), ai_client=stub)
    first = client.get(f"/api/leads/{LEAD_ID}/analysis")
    second = client.get(f"/api/leads/{LEAD_ID}/analysis")
    assert first.status_code == 200
    assert second.status_code == 200
    assert stub.calls == 1


def test_r6_ac1_accept_is_recorded_in_the_session() -> None:
    client = _client(_lead())
    client.get(f"/api/leads/{LEAD_ID}/analysis")
    response = client.post(
        f"/api/leads/{LEAD_ID}/analysis/next-action",
        json={"decision": "accept"},
    )
    assert response.status_code == 200
    assert response.json()["decision"] == "Accepted"
    again = client.get(f"/api/leads/{LEAD_ID}/analysis")
    assert again.json()["nextBestAction"]["decision"] == "Accepted"


def test_r6_ac2_dismiss_is_recorded_in_the_session() -> None:
    client = _client(_lead())
    client.get(f"/api/leads/{LEAD_ID}/analysis")
    response = client.post(
        f"/api/leads/{LEAD_ID}/analysis/next-action",
        json={"decision": "dismiss"},
    )
    assert response.json()["decision"] == "Dismissed"


def test_invalid_next_action_decision_returns_400() -> None:
    client = _client(_lead())
    client.get(f"/api/leads/{LEAD_ID}/analysis")
    response = client.post(
        f"/api/leads/{LEAD_ID}/analysis/next-action",
        json={"decision": "later"},
    )
    assert response.status_code == 400


def test_next_action_without_cached_recommendation_returns_404() -> None:
    response = _client(_lead()).post(
        f"/api/leads/{LEAD_ID}/analysis/next-action",
        json={"decision": "accept"},
    )
    assert response.status_code == 404


def test_activity_failure_still_returns_analysis() -> None:
    stub = _StubAi()
    response = _client(_lead(), ai_client=stub, activity_status=500).get(
        f"/api/leads/{LEAD_ID}/analysis"
    )
    assert response.status_code == 200
    assert "call_first_contact" not in stub.payload["allowedActions"]
    assert response.json()["activity"]["error"] == "Activity could not be loaded"


def test_rejected_token_clears_the_session() -> None:
    response = _client(_lead(), lead_status=401).get(f"/api/leads/{LEAD_ID}/analysis")
    assert response.status_code == 401


def test_unavailable_lead_service_returns_502() -> None:
    response = _client(_lead(), lead_status=500).get(f"/api/leads/{LEAD_ID}/analysis")
    assert response.status_code == 502

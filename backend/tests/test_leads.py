import logging
from datetime import UTC, datetime, timedelta

import httpx
from app.integrations.playclay_auth import PlayClayAuthClient
from app.integrations.playclay_leads import PlayClayLeadsClient
from app.main import create_app
from app.store.session_store import SessionStore
from fastapi.testclient import TestClient

SYNTHETIC_TOKEN = "synthetic-cognito-token"
SYNTHETIC_ORG = "org-synthetic"
SESSION_ID = "session-leads"


def _lead(**overrides) -> dict:
    record = {
        "_id": "lead-complete",
        "lead_name": "Rep Lead",
        "first_name": "Rep",
        "last_name": "Lead",
        "company": "Example Co",
        "email": "lead.one@example.test",
        "phone": "90000 10001",
        "enquiry_source": "Email",
        "lead_source": "Web",
        "lead_status": "New",
        "owner": [{"owner_id": "1001", "owner_name": "Rep One"}],
        "created_date": "2026-12-15T15:18:33.597Z",
        "org_id": SYNTHETIC_ORG,
    }
    record.update(overrides)
    return record


def _store() -> SessionStore:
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
    return store


def _client(handler, store: SessionStore | None = None) -> TestClient:
    leads_client = PlayClayLeadsClient(
        base_url="https://playclay.example.test",
        path="/dev/playclay/leads",
        transport=httpx.MockTransport(handler),
    )
    auth_client = PlayClayAuthClient(
        login_url="https://playclay.example.test/login",
        transport=httpx.MockTransport(lambda request: httpx.Response(500)),
    )
    app = create_app(
        session_store=store or _store(),
        auth_client=auth_client,
        leads_client=leads_client,
    )
    client = TestClient(app)
    client.cookies.set("session_id", SESSION_ID)
    return client


def test_r16_ac1_lead_list_calls_playclay_with_session_token_and_org() -> None:
    seen: dict = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["url"] = str(request.url)
        seen["authorization"] = request.headers.get("authorization")
        seen["params"] = dict(request.url.params)
        return httpx.Response(
            200,
            json={
                "statusCode": 1000,
                "statusDescription": "Success",
                "records": [_lead()],
                "total": 1,
            },
        )

    response = _client(handler).get("/api/leads")

    assert response.status_code == 200
    body = response.json()
    assert body["leads"][0]["id"] == "lead-complete"
    assert body["leads"][0]["name"] == "Rep Lead"
    assert body["leads"][0]["company"] == "Example Co"
    assert body["leads"][0]["status"] == "New"
    assert body["leads"][0]["source"] == "Email"
    assert body["leads"][0]["owner"] == "Rep One"
    assert body["leads"][0]["createdDate"] == "2026-12-15T15:18:33.597Z"
    assert SYNTHETIC_TOKEN not in response.text
    assert seen["authorization"] == SYNTHETIC_TOKEN
    assert seen["params"]["orgId"] == SYNTHETIC_ORG
    assert seen["params"]["includeTotal"] == "true"
    assert "/dev/playclay/leads" in seen["url"]


def test_r12_ac2_empty_playclay_list_returns_no_leads() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={"statusCode": 1000, "statusDescription": "Success", "records": [], "total": 0},
        )

    response = _client(handler).get("/api/leads")

    assert response.status_code == 200
    assert response.json()["leads"] == []
    assert response.json()["total"] == 0


def test_r12_ac3_missing_lead_fields_are_empty() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "statusCode": 1000,
                "records": [{"_id": "lead-sparse", "lead_name": "Sparse Lead"}],
                "total": 1,
            },
        )

    lead = _client(handler).get("/api/leads").json()["leads"][0]

    assert lead["name"] == "Sparse Lead"
    assert lead["company"] is None
    assert lead["status"] is None
    assert lead["source"] is None
    assert lead["owner"] is None
    assert lead["createdDate"] is None
    assert lead["email"] is None
    assert lead["phone"] is None


def test_r12_ac4_only_leads_returned_by_playclay_are_listed() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={"statusCode": 1000, "records": [_lead(_id="lead-allowed")], "total": 1},
        )

    ids = [lead["id"] for lead in _client(handler).get("/api/leads").json()["leads"]]

    assert ids == ["lead-allowed"]
    assert "lead-other" not in ids


def test_r16_ac2_rejected_token_returns_401() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"message": "Unauthorized"})

    client = _client(handler)
    response = client.get("/api/leads")

    assert response.status_code == 401
    assert SYNTHETIC_TOKEN not in response.text
    assert client.get("/api/session").status_code == 401


def test_r18_ac2_playclay_failure_returns_502_and_no_leads() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("unavailable", request=request)

    response = _client(handler).get("/api/leads")

    assert response.status_code == 502
    assert response.json()["detail"] == "Leads could not be loaded"
    assert "leads" not in response.json()


def test_unsigned_leads_request_returns_401() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise AssertionError("PlayClay should not be called without a session")

    client = _client(handler)
    client.cookies.clear()
    response = client.get("/api/leads")

    assert response.status_code == 401


def test_lead_records_and_token_are_absent_from_logs(caplog) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={"statusCode": 1000, "records": [_lead()], "total": 1},
        )

    with caplog.at_level(logging.DEBUG):
        response = _client(handler).get("/api/leads")

    assert response.status_code == 200
    assert SYNTHETIC_TOKEN not in caplog.text
    assert "lead.one@example.test" not in caplog.text
    assert "Rep Lead" not in caplog.text

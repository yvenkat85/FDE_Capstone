from datetime import UTC, datetime, timedelta

import httpx
from app.integrations.playclay_activities import (
    ActivitiesUnavailable,
    PlayClayActivitiesClient,
    map_activity,
)
from app.integrations.playclay_auth import PlayClayAuthClient
from app.integrations.playclay_leads import PlayClayLeadsClient, map_lead
from app.main import create_app
from app.store.session_store import SessionStore
from fastapi.testclient import TestClient

SYNTHETIC_TOKEN = "synthetic-cognito-token"
SYNTHETIC_ORG = "org-synthetic"
SESSION_ID = "session-details"
LEAD_ID = "lead-complete"


def _lead(**overrides) -> dict:
    record = {
        "_id": LEAD_ID,
        "lead_name": "Rep Lead",
        "first_name": "Rep",
        "last_name": "Lead",
        "company": "Example Co",
        "email": "lead.one@example.test",
        "phone": "90000 10001",
        "lead_source": "Email",
        "lead_status": "New",
        "owner": [
            {
                "owner_id": 1001,
                "owner_name": "Rep One",
                "owner_username": "rep.one@example.test",
            }
        ],
        "created_date": "2026-12-15T15:18:33.597Z",
        "lastModified": "2026-12-16T10:00:00.000Z",
        "org_id": SYNTHETIC_ORG,
        "is_deleted": False,
    }
    record.update(overrides)
    return record


def _activity(**overrides) -> dict:
    record = {
        "_id": "activity-1",
        "lead_id": LEAD_ID,
        "activity_type": "Call",
        "start_date": "2026-12-16",
        "start_time": "10:30",
        "description": "Intro call",
        "created_date": "2026-12-16T10:30:00.000Z",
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


def _client(lead_handler, activity_handler) -> TestClient:
    leads_client = PlayClayLeadsClient(
        base_url="https://playclay.example.test",
        path="/dev/playclay/leads",
        transport=httpx.MockTransport(lead_handler),
    )
    activities_client = PlayClayActivitiesClient(
        base_url="https://playclay.example.test",
        path="/dev/playclay/activity",
        transport=httpx.MockTransport(activity_handler),
    )
    auth_client = PlayClayAuthClient(
        login_url="https://playclay.example.test/login",
        transport=httpx.MockTransport(lambda request: httpx.Response(500)),
    )
    app = create_app(
        session_store=_store(),
        auth_client=auth_client,
        leads_client=leads_client,
        activities_client=activities_client,
    )
    client = TestClient(app)
    client.cookies.set("session_id", SESSION_ID)
    return client


def test_r16_lead_details_calls_playclay_with_token_org_and_lead_id() -> None:
    seen: dict = {}

    def lead_handler(request: httpx.Request) -> httpx.Response:
        seen["params"] = dict(request.url.params)
        seen["authorization"] = request.headers.get("authorization")
        return httpx.Response(
            200,
            json={"statusCode": 1000, "statusDescription": "Success", "records": [_lead()]},
        )

    def activity_handler(request: httpx.Request) -> httpx.Response:
        raise AssertionError("details lookup should not call activities")

    response = _client(lead_handler, activity_handler).get(f"/api/leads/{LEAD_ID}")

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == LEAD_ID
    assert body["name"] == "Rep Lead"
    assert body["company"] == "Example Co"
    assert body["status"] == "New"
    assert SYNTHETIC_TOKEN not in response.text
    assert seen["authorization"] == SYNTHETIC_TOKEN
    assert seen["params"] == {
        "orgId": SYNTHETIC_ORG,
        "offset": "0",
        "limit": "1",
        "leadId": LEAD_ID,
    }


def test_r15_missing_or_mismatched_lead_returns_404() -> None:
    def lead_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={"statusCode": 1000, "records": [_lead(_id="other-lead")]},
        )

    def activity_handler(request: httpx.Request) -> httpx.Response:
        raise AssertionError("missing lead should not load activities")

    response = _client(lead_handler, activity_handler).get(f"/api/leads/{LEAD_ID}")

    assert response.status_code == 404
    assert response.json()["detail"] == "The lead is not available"
    assert "Rep Lead" not in response.text
    assert "other-lead" not in response.text


def test_r17_ac1_activities_call_playclay_with_session_token() -> None:
    seen: dict = {}

    def lead_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"statusCode": 1000, "records": [_lead()]})

    def activity_handler(request: httpx.Request) -> httpx.Response:
        seen["params"] = dict(request.url.params)
        seen["authorization"] = request.headers.get("authorization")
        seen["path"] = request.url.path
        return httpx.Response(
            200,
            json={"statusCode": 1000, "records": [_activity()], "total": 1},
        )

    response = _client(lead_handler, activity_handler).get(f"/api/leads/{LEAD_ID}/activities")

    assert response.status_code == 200
    body = response.json()
    assert body["activities"][0]["id"] == "activity-1"
    assert body["activities"][0]["type"] == "Call"
    assert body["activities"][0]["subject"] == "Intro call"
    assert SYNTHETIC_TOKEN not in response.text
    assert seen["authorization"] == SYNTHETIC_TOKEN
    assert seen["path"] == "/dev/playclay/activity"
    assert seen["params"]["orgId"] == SYNTHETIC_ORG
    assert seen["params"]["leadId"] == LEAD_ID
    assert seen["params"]["limit"] == "100"
    assert seen["params"]["includeTotal"] == "true"


def test_r14_ac3_empty_activity_list_returns_no_activities() -> None:
    def lead_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"statusCode": 1000, "records": [_lead()]})

    def activity_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"statusCode": 1000, "records": [], "total": 0})

    response = _client(lead_handler, activity_handler).get(f"/api/leads/{LEAD_ID}/activities")

    assert response.status_code == 200
    assert response.json()["activities"] == []


def test_r18_ac1_activity_failure_returns_502() -> None:
    def lead_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"statusCode": 1000, "records": [_lead()]})

    def activity_handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("unavailable", request=request)

    client = _client(lead_handler, activity_handler)
    lead = client.get(f"/api/leads/{LEAD_ID}")
    activities = client.get(f"/api/leads/{LEAD_ID}/activities")

    assert lead.status_code == 200
    assert lead.json()["name"] == "Rep Lead"
    assert activities.status_code == 502
    assert activities.json()["detail"] == "Activity could not be loaded"


def test_rejected_token_on_lead_details_returns_401() -> None:
    def lead_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"message": "Unauthorized"})

    def activity_handler(request: httpx.Request) -> httpx.Response:
        raise AssertionError("rejected token should stop")

    client = _client(lead_handler, activity_handler)
    response = client.get(f"/api/leads/{LEAD_ID}")

    assert response.status_code == 401
    assert client.get("/api/session").status_code == 401


def test_lead_details_failure_returns_502() -> None:
    def lead_handler(request: httpx.Request) -> httpx.Response:
        raise httpx.TimeoutException("timed out", request=request)

    def activity_handler(request: httpx.Request) -> httpx.Response:
        raise AssertionError("lead failure should not load activities")

    response = _client(lead_handler, activity_handler).get(f"/api/leads/{LEAD_ID}")

    assert response.status_code == 502
    assert response.json()["detail"] == "Lead could not be loaded"


def test_activities_for_missing_lead_return_404() -> None:
    def lead_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"statusCode": 1000, "records": []})

    def activity_handler(request: httpx.Request) -> httpx.Response:
        raise AssertionError("missing lead should not call activities")

    response = _client(lead_handler, activity_handler).get(f"/api/leads/{LEAD_ID}/activities")

    assert response.status_code == 404
    assert response.json()["detail"] == "The lead is not available"


def test_activity_token_rejection_returns_401() -> None:
    def lead_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"statusCode": 1000, "records": [_lead()]})

    def activity_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(403, json={"message": "Forbidden"})

    client = _client(lead_handler, activity_handler)
    response = client.get(f"/api/leads/{LEAD_ID}/activities")

    assert response.status_code == 401
    assert client.get("/api/session").status_code == 401


def test_activity_mapper_and_error_responses() -> None:
    assert map_activity({"activity_type": "Call"}, LEAD_ID) is None
    assert map_activity({"_id": "a1", "is_deleted": True}, LEAD_ID) is None
    assert map_activity({"_id": "a1", "lead_id": "other"}, LEAD_ID) is None
    dated = map_activity({"_id": "a1", "start_date": "2026-12-16"}, LEAD_ID)
    assert dated is not None
    assert dated["occurredAt"] == "2026-12-16"
    created = map_activity({"_id": "a2", "created_date": "2026-12-16T10:00:00Z"}, LEAD_ID)
    assert created is not None
    assert created["occurredAt"] == "2026-12-16T10:00:00Z"

    def timeout_handler(request: httpx.Request) -> httpx.Response:
        raise httpx.TimeoutException("timed out", request=request)

    timeout_client = PlayClayActivitiesClient(
        base_url="https://playclay.example.test",
        transport=httpx.MockTransport(timeout_handler),
    )
    try:
        timeout_client.list_activities(SYNTHETIC_TOKEN, SYNTHETIC_ORG, LEAD_ID)
        raise AssertionError("timeout should fail")
    except ActivitiesUnavailable:
        pass

    def bad_json(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, text="not-json")

    json_client = PlayClayActivitiesClient(
        base_url="https://playclay.example.test",
        transport=httpx.MockTransport(bad_json),
    )
    try:
        json_client.list_activities(SYNTHETIC_TOKEN, SYNTHETIC_ORG, LEAD_ID)
        raise AssertionError("invalid json should fail")
    except ActivitiesUnavailable:
        pass

    def bad_status(request: httpx.Request) -> httpx.Response:
        return httpx.Response(500, json={"statusCode": 1000})

    status_client = PlayClayActivitiesClient(
        base_url="https://playclay.example.test",
        transport=httpx.MockTransport(bad_status),
    )
    try:
        status_client.list_activities(SYNTHETIC_TOKEN, SYNTHETIC_ORG, LEAD_ID)
        raise AssertionError("http error should fail")
    except ActivitiesUnavailable:
        pass

    def bad_business(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"statusCode": 1002, "records": []})

    business_client = PlayClayActivitiesClient(
        base_url="https://playclay.example.test",
        transport=httpx.MockTransport(bad_business),
    )
    try:
        business_client.list_activities(SYNTHETIC_TOKEN, SYNTHETIC_ORG, LEAD_ID)
        raise AssertionError("business error should fail")
    except ActivitiesUnavailable:
        pass

    def no_records(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"statusCode": 1000})

    records_client = PlayClayActivitiesClient(
        base_url="https://playclay.example.test",
        transport=httpx.MockTransport(no_records),
    )
    try:
        records_client.list_activities(SYNTHETIC_TOKEN, SYNTHETIC_ORG, LEAD_ID)
        raise AssertionError("missing records should fail")
    except ActivitiesUnavailable:
        pass


def test_lead_mapper_uses_name_parts_and_skips_deleted() -> None:
    mapped = map_lead({"_id": "lead-2", "first_name": "Sam", "last_name": "Draft"})
    assert mapped is not None
    assert mapped["name"] == "Sam Draft"
    assert map_lead({"lead_name": "No Id"}) is None
    assert map_lead({"_id": "gone", "is_deleted": True}) is None


def test_list_token_rejection_returns_401() -> None:
    def lead_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"message": "Unauthorized"})

    def activity_handler(request: httpx.Request) -> httpx.Response:
        raise AssertionError("list should not call activities")

    client = _client(lead_handler, activity_handler)
    response = client.get("/api/leads")

    assert response.status_code == 401

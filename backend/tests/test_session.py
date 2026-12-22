import base64
import json
import logging
from datetime import UTC, datetime, timedelta

import httpx
from app.integrations.playclay_auth import LOGIN_PASSWORD_PREFIX, PlayClayAuthClient
from app.main import create_app
from app.store.session_store import SessionStore
from fastapi.testclient import TestClient

SYNTHETIC_USER = "rep.one@example.test"
SYNTHETIC_PASSWORD = "synthetic-pass"
SYNTHETIC_TOKEN = "synthetic-cognito-token"


def _success_payload() -> dict:
    return {
        "statusCode": 1000,
        "statusDescription": "Success",
        "cognitoToken": SYNTHETIC_TOKEN,
        "externalId": "11111111-1111-4111-8111-111111111111",
        "userName": SYNTHETIC_USER,
        "firstName": "Rep",
        "lastName": "One",
        "userId": 1001,
        "age": None,
        "designation": None,
        "gender": None,
        "demographicProfile": None,
        "customerId": 1,
        "organizationId": "org-synthetic",
        "active": 1,
    }


def _client(handler) -> TestClient:
    transport = httpx.MockTransport(handler)
    auth_client = PlayClayAuthClient(
        login_url="https://playclay.example.test/login",
        transport=transport,
    )
    app = create_app(session_store=SessionStore(), auth_client=auth_client)
    return TestClient(app)


def test_r9_ac1_valid_credentials_create_session_without_returning_token() -> None:
    calls: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        return httpx.Response(200, json=_success_payload())

    client = _client(handler)
    response = client.post(
        "/api/session",
        json={"userName": SYNTHETIC_USER, "password": SYNTHETIC_PASSWORD},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["signedIn"] is True
    assert SYNTHETIC_TOKEN not in response.text
    assert SYNTHETIC_PASSWORD not in response.text
    assert "cognitoToken" not in body
    assert "password" not in body
    cookie = response.cookies.get("session_id")
    assert cookie
    assert calls
    sent = json.loads(calls[0].read())
    expected = base64.b64encode(
        (LOGIN_PASSWORD_PREFIX + SYNTHETIC_PASSWORD)[::-1].encode("latin-1")
    ).decode()
    assert sent["userName"] == SYNTHETIC_USER
    assert sent["password"] == expected
    assert sent["password"] != base64.b64encode(SYNTHETIC_PASSWORD.encode()).decode()
    assert sent["isEncrypted"] is True
    assert sent["appName"] == "PlayClay"
    assert sent["channel"] == "Web"
    assert SYNTHETIC_PASSWORD not in json.dumps(sent)


def test_r9_ac2_empty_credentials_return_400_and_skip_authentication_service() -> None:
    calls: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        return httpx.Response(200, json=_success_payload())

    client = _client(handler)

    empty_user = client.post("/api/session", json={"userName": "", "password": SYNTHETIC_PASSWORD})
    empty_password = client.post("/api/session", json={"userName": SYNTHETIC_USER, "password": ""})

    assert empty_user.status_code == 400
    assert empty_password.status_code == 400
    assert calls == []


def test_r10_ac1_rejected_credentials_return_401() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"statusCode": 1001, "statusDescription": "Failed"})

    client = _client(handler)
    response = client.post(
        "/api/session",
        json={"userName": SYNTHETIC_USER, "password": SYNTHETIC_PASSWORD},
    )

    assert response.status_code == 401
    assert SYNTHETIC_TOKEN not in response.text
    assert "session_id" not in response.cookies


def test_r10_ac2_authentication_service_failure_returns_503() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("unavailable", request=request)

    client = _client(handler)
    response = client.post(
        "/api/session",
        json={"userName": SYNTHETIC_USER, "password": SYNTHETIC_PASSWORD},
    )

    assert response.status_code == 503


def test_r11_ac1_missing_or_expired_session_returns_401() -> None:
    store = SessionStore()
    expired_id = "expired-session"
    store.put(
        expired_id,
        {
            "playClayToken": SYNTHETIC_TOKEN,
            "expiresAt": (datetime.now(UTC) - timedelta(minutes=1)).isoformat(),
            "repRef": "1001",
        },
    )
    auth_client = PlayClayAuthClient(
        login_url="https://playclay.example.test/login",
        transport=httpx.MockTransport(lambda request: httpx.Response(500)),
    )
    client = TestClient(create_app(session_store=store, auth_client=auth_client))

    missing = client.get("/api/session")
    client.cookies.set("session_id", expired_id)
    expired = client.get("/api/session")
    client.cookies.set("session_id", "unknown-session")
    unknown = client.get("/api/session")

    assert missing.status_code == 401
    assert expired.status_code == 401
    assert unknown.status_code == 401


def test_nfr4_ac1_password_and_token_are_absent_from_logs(caplog) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=_success_payload())

    client = _client(handler)
    with caplog.at_level(logging.DEBUG):
        response = client.post(
            "/api/session",
            json={"userName": SYNTHETIC_USER, "password": SYNTHETIC_PASSWORD},
        )

    log_text = caplog.text
    assert response.status_code == 200
    assert SYNTHETIC_PASSWORD not in log_text
    assert SYNTHETIC_TOKEN not in log_text


def test_successful_session_can_be_read_and_cleared() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=_success_payload())

    client = _client(handler)
    created = client.post(
        "/api/session",
        json={"userName": SYNTHETIC_USER, "password": SYNTHETIC_PASSWORD},
    )
    assert created.status_code == 200

    current = client.get("/api/session")
    assert current.status_code == 200
    assert current.json() == {"signedIn": True}
    assert SYNTHETIC_TOKEN not in current.text

    cleared = client.delete("/api/session")
    assert cleared.status_code == 200
    assert cleared.json() == {"signedIn": False}
    assert client.get("/api/session").status_code == 401


def test_delete_session_without_cookie_returns_401() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(500)

    client = _client(handler)
    response = client.delete("/api/session")

    assert response.status_code == 401


def test_playclay_unavailable_and_inactive_user_fail_closed() -> None:
    def timeout_handler(request: httpx.Request) -> httpx.Response:
        raise httpx.TimeoutException("timed out", request=request)

    timeout_client = _client(timeout_handler)
    timeout_response = timeout_client.post(
        "/api/session",
        json={"userName": SYNTHETIC_USER, "password": SYNTHETIC_PASSWORD},
    )
    assert timeout_response.status_code == 503

    def error_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(500, json={"statusDescription": "error"})

    error_client = _client(error_handler)
    error_response = error_client.post(
        "/api/session",
        json={"userName": SYNTHETIC_USER, "password": SYNTHETIC_PASSWORD},
    )
    assert error_response.status_code == 503

    def invalid_json_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, text="not-json")

    json_client = _client(invalid_json_handler)
    json_response = json_client.post(
        "/api/session",
        json={"userName": SYNTHETIC_USER, "password": SYNTHETIC_PASSWORD},
    )
    assert json_response.status_code == 503

    inactive = _success_payload()
    inactive["active"] = 0

    def inactive_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=inactive)

    inactive_client = _client(inactive_handler)
    inactive_response = inactive_client.post(
        "/api/session",
        json={"userName": SYNTHETIC_USER, "password": SYNTHETIC_PASSWORD},
    )
    assert inactive_response.status_code == 401

    missing_token = _success_payload()
    missing_token["cognitoToken"] = ""

    def missing_token_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=missing_token)

    token_client = _client(missing_token_handler)
    token_response = token_client.post(
        "/api/session",
        json={"userName": SYNTHETIC_USER, "password": SYNTHETIC_PASSWORD},
    )
    assert token_response.status_code == 503
    assert SYNTHETIC_TOKEN not in token_response.text

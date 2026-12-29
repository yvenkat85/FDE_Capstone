import httpx
import pytest
from app.integrations.playclay_auth import PlayClayAuthClient
from app.main import create_app
from fastapi.testclient import TestClient

SITE = "https://site.example.test"
SIGN_IN = {"userName": "rep.one@example.test", "password": "synthetic-pass"}


def _client() -> TestClient:
    payload = {
        "statusCode": 1000,
        "cognitoToken": "synthetic-cognito-token",
        "userId": 1001,
        "organizationId": "org-synthetic",
        "active": 1,
    }
    transport = httpx.MockTransport(lambda request: httpx.Response(200, json=payload))
    app = create_app(auth_client=PlayClayAuthClient(transport=transport))
    return TestClient(app, base_url="https://api.example.test")


@pytest.fixture
def hosted(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("FRONTEND_ORIGIN", SITE)
    monkeypatch.setenv("RENDER_GIT_COMMIT", "abc123")
    return _client()


def test_health_reports_the_deployed_commit(hosted: TestClient) -> None:
    assert hosted.get("/api/health").json() == {"status": "ok", "commit": "abc123"}


def test_only_the_hosted_site_may_call_the_api(hosted: TestClient) -> None:
    allowed = hosted.get("/api/session", headers={"Origin": SITE})
    other = hosted.get("/api/session", headers={"Origin": "https://other.example.test"})

    assert allowed.headers["access-control-allow-origin"] == SITE
    assert allowed.headers["access-control-allow-credentials"] == "true"
    assert "access-control-allow-origin" not in other.headers


def test_hosted_cookie_works_from_the_other_site_and_can_be_cleared(hosted: TestClient) -> None:
    cookie = hosted.post("/api/session", json=SIGN_IN).headers["set-cookie"].lower()
    for part in ("httponly", "secure", "samesite=none", "partitioned"):
        assert part in cookie
    assert hosted.get("/api/session").status_code == 200

    cleared = hosted.delete("/api/session").headers["set-cookie"].lower()
    assert "max-age=0" in cleared
    assert "partitioned" in cleared


def test_localhost_cookie_is_unchanged(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("FRONTEND_ORIGIN", raising=False)
    cookie = _client().post("/api/session", json=SIGN_IN).headers["set-cookie"].lower()
    assert "samesite=lax" in cookie
    assert "secure" not in cookie
    assert "partitioned" not in cookie

from app.main import app
from fastapi.testclient import TestClient


def test_get_session_without_cookie_returns_401() -> None:
    client = TestClient(app)

    response = client.get("/api/session")

    assert response.status_code == 401
    body = response.json()
    assert "token" not in str(body).lower()
    assert "password" not in str(body).lower()

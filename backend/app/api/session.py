"""Session APIs. The PlayClay token never leaves the server."""

import os

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.services.auth import AuthService, AuthUnavailable, InvalidCredentials

router = APIRouter()

SESSION_COOKIE = "session_id"


class SessionCreateRequest(BaseModel):
    userName: str = ""
    password: str = ""


def _write_cookie(response: JSONResponse, value: str, max_age: int | None = None) -> None:
    # FRONTEND_ORIGIN is set only when the site is hosted on a different domain from this API.
    # The browser then needs a cross-site cookie. "Partitioned" ties it to that one site, and is
    # added by hand because Python 3.13 cannot write it.
    hosted = bool(os.environ.get("FRONTEND_ORIGIN"))
    response.set_cookie(
        key=SESSION_COOKIE,
        value=value,
        max_age=max_age,
        httponly=True,
        samesite="none" if hosted else "lax",
        secure=hosted,
        path="/",
    )
    if hosted:
        response.headers["set-cookie"] += "; Partitioned"


def _auth(request: Request) -> AuthService:
    return request.app.state.auth_service


@router.post("/session")
def create_session(payload: SessionCreateRequest, request: Request) -> JSONResponse:
    user_name = payload.userName.strip()
    password = payload.password
    if not user_name or not password:
        return JSONResponse(status_code=400, content={"detail": "Enter both email and password."})

    try:
        session_id = _auth(request).create_session(user_name, password)
    except InvalidCredentials:
        return JSONResponse(status_code=401, content={"detail": "Sign-in failed"})
    except AuthUnavailable:
        return JSONResponse(
            status_code=503,
            content={"detail": "Sign-in is unavailable. Try again later."},
        )

    response = JSONResponse(status_code=200, content={"signedIn": True})
    _write_cookie(response, session_id)
    return response


@router.get("/session")
def read_session(request: Request) -> JSONResponse:
    record = _auth(request).read_session(request.cookies.get(SESSION_COOKIE))
    if record is None:
        return JSONResponse(status_code=401, content={"detail": "Not signed in"})
    return JSONResponse(status_code=200, content={"signedIn": True})


@router.delete("/session")
def delete_session(request: Request) -> JSONResponse:
    session_id = request.cookies.get(SESSION_COOKIE)
    auth = _auth(request)
    if auth.read_session(session_id) is None:
        return JSONResponse(status_code=401, content={"detail": "Not signed in"})
    auth.clear_session(session_id)
    cleared = JSONResponse(status_code=200, content={"signedIn": False})
    _write_cookie(cleared, "", max_age=0)
    return cleared

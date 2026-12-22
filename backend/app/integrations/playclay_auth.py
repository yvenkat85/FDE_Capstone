"""PlayClay Login Service adapter.

Contract source: QA_PlayClay_Login_Service.docx
POST https://api.devfocal.net/dev/baton/auth/playclay/login/v1
"""

from __future__ import annotations

import base64
import logging
from dataclasses import dataclass
from typing import Any

import httpx

logger = logging.getLogger(__name__)

LOGIN_SUCCESS = 1000
DEFAULT_LOGIN_URL = "https://api.devfocal.net/dev/baton/auth/playclay/login/v1"
# The QA web client does not Base64-encode the password alone. With isEncrypted true it sends
# Base64(reverse(prefix + password)), which is what the live login service accepts.
LOGIN_PASSWORD_PREFIX = "my@@Key:"


class InvalidCredentials(Exception):
    """Raised when PlayClay rejects the credentials."""


class AuthUnavailable(Exception):
    """Raised when the PlayClay Login service cannot be used."""


@dataclass(frozen=True)
class AuthResult:
    token: str
    rep_ref: str
    organization_id: str
    user_name: str


def encode_password(password: str) -> str:
    """Match the QA PlayClay client: prefix, reverse, then Base64."""
    combined = f"{LOGIN_PASSWORD_PREFIX}{password}"
    try:
        raw = combined[::-1].encode("latin-1")
    except UnicodeEncodeError as exc:
        raise InvalidCredentials() from exc
    return base64.b64encode(raw).decode("ascii")


class PlayClayAuthClient:
    def __init__(
        self,
        login_url: str = DEFAULT_LOGIN_URL,
        timeout: float = 5.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._login_url = login_url
        self._timeout = timeout
        self._transport = transport

    def sign_in(self, user_name: str, password: str) -> AuthResult:
        body = {
            "userName": user_name,
            "password": encode_password(password),
            "isEncrypted": True,
            "appName": "PlayClay",
            "channel": "Web",
        }
        try:
            with httpx.Client(timeout=self._timeout, transport=self._transport) as client:
                response = client.post(
                    self._login_url,
                    json=body,
                    headers={
                        "content-type": "application/json",
                        "accept": "application/json, text/plain, */*",
                    },
                )
        except httpx.TimeoutException as exc:
            raise AuthUnavailable("PlayClay Login service timed out") from exc
        except httpx.HTTPError as exc:
            raise AuthUnavailable("PlayClay Login service could not be reached") from exc

        logger.info("PlayClay login service responded with HTTP %s", response.status_code)
        if response.status_code != 200:
            raise AuthUnavailable("PlayClay Login service returned an error")

        try:
            payload = response.json()
        except ValueError as exc:
            raise AuthUnavailable(
                "PlayClay Login service returned a response that is not JSON"
            ) from exc

        if not isinstance(payload, dict) or payload.get("statusCode") != LOGIN_SUCCESS:
            status_code = payload.get("statusCode") if isinstance(payload, dict) else None
            logger.info("PlayClay sign-in was not successful statusCode=%s", status_code)
            raise InvalidCredentials()
        if payload.get("active") != 1:
            logger.info("PlayClay sign-in returned a user who is not active")
            raise InvalidCredentials()
        return self._result(payload)

    def _result(self, payload: dict[str, Any]) -> AuthResult:
        token = payload.get("cognitoToken")
        organization_id = payload.get("organizationId")
        if not isinstance(token, str) or not token.strip():
            raise AuthUnavailable("PlayClay Login service did not return a token")
        if not isinstance(organization_id, str) or not organization_id.strip():
            raise AuthUnavailable("PlayClay Login service did not return an organizationId")

        user_id = payload.get("userId")
        if isinstance(user_id, bool) or not isinstance(user_id, int):
            external_id = payload.get("externalId")
            if not isinstance(external_id, str) or not external_id.strip():
                raise AuthUnavailable("PlayClay Login service did not return a user id")
            rep_ref = external_id.strip()
        else:
            rep_ref = str(user_id)

        user_name = payload.get("userName")
        resolved_name = user_name.strip() if isinstance(user_name, str) else ""
        return AuthResult(
            token=token.strip(),
            rep_ref=rep_ref,
            organization_id=organization_id.strip(),
            user_name=resolved_name,
        )

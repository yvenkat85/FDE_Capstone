"""Session authentication. Passwords are checked and discarded, never stored."""

from __future__ import annotations

import secrets
from datetime import UTC, datetime, timedelta
from typing import Any

from app.integrations.playclay_auth import AuthUnavailable, InvalidCredentials, PlayClayAuthClient
from app.store.session_store import SessionStore

SESSION_TTL = timedelta(minutes=60)


class AuthService:
    def __init__(self, store: SessionStore, auth_client: PlayClayAuthClient) -> None:
        self._store = store
        self._auth_client = auth_client

    def create_session(self, user_name: str, password: str) -> str:
        result = self._auth_client.sign_in(user_name, password)
        session_id = secrets.token_urlsafe(32)
        expires_at = datetime.now(UTC) + SESSION_TTL
        self._store.put(
            session_id,
            {
                "playClayToken": result.token,
                "repRef": result.rep_ref,
                "organizationId": result.organization_id,
                "expiresAt": expires_at.isoformat(),
                "cache": {},
                "decisions": [],
                "flags": [],
                "audit": [],
            },
        )
        return session_id

    def read_session(self, session_id: str | None) -> dict[str, Any] | None:
        if not session_id:
            return None
        record = self._store.get(session_id)
        if record is None:
            return None
        expires_at = datetime.fromisoformat(str(record["expiresAt"]))
        if expires_at <= datetime.now(UTC):
            self._store.clear(session_id)
            return None
        return record

    def clear_session(self, session_id: str | None) -> None:
        if session_id:
            self._store.clear(session_id)


__all__ = ["AuthService", "AuthUnavailable", "InvalidCredentials"]

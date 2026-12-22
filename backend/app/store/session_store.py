"""Process-memory session store. Records are never written to disk."""

from __future__ import annotations

from copy import deepcopy
from typing import Any


class SessionStore:
    def __init__(self) -> None:
        self._records: dict[str, dict[str, Any]] = {}

    def put(self, session_id: str, record: dict[str, Any]) -> None:
        self._records[session_id] = deepcopy(record)

    def get(self, session_id: str) -> dict[str, Any] | None:
        record = self._records.get(session_id)
        if record is None:
            return None
        return deepcopy(record)

    def clear(self, session_id: str) -> None:
        self._records.pop(session_id, None)

    def clear_all(self) -> None:
        self._records.clear()

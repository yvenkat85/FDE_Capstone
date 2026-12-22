"""Strip personal data before any model request."""

from __future__ import annotations

from typing import Any

PERSONAL_FIELDS = {"name", "email", "phone", "firstName", "lastName", "ip", "gender"}


def _text(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def redact_lead(lead: dict[str, Any]) -> dict[str, str | None]:
    redacted: dict[str, str | None] = {}
    for key, value in lead.items():
        if key in PERSONAL_FIELDS:
            continue
        redacted[key] = _text(value) if not isinstance(value, (dict, list)) else None
    title = redacted.get("title")
    company = redacted.get("company")
    if title and company:
        redacted.pop("company", None)
    return redacted

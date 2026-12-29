"""OpenAI gateway. The API key stays on the server and is never logged."""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any

import httpx

from app.ai.redact import redact_lead

logger = logging.getLogger(__name__)

# gpt-5 / GPT-5.0 was shut down on 2026-12-11. gpt-5.1 is the nearest GPT-5 model still served.
DEFAULT_MODEL = "gpt-5.1"
OPENAI_URL = "https://api.openai.com/v1/chat/completions"

NEXT_ACTIONS = {
    "call_first_contact": "Call the lead for first contact",
    "email_introduction": "Send an introduction email",
    "research_account": "Research the company before contact",
    "assign_owner": "Ask a manager to assign an owner",
    "re_engage": "Re-engage the stalled lead",
    "check_duplicate": "Check for a duplicate record before contact",
}

# These only make sense for a lead that nobody has contacted yet.
FIRST_CONTACT_ACTIONS = {"call_first_contact", "email_introduction"}

PROMPT = """You write grounded lead analysis. Use only the supplied source data.
Return JSON with keys summary, risks and nextBestAction.
summary and risks are arrays of {text, sourceIds}.
nextBestAction is {actionId, reason, sourceIds} or null.
Every statement must cite sourceIds from the payload.
Do not invent facts, names, emails, phones, budgets or dates.
Do not include email text, call scripts or suggested wording.
nextBestAction.actionId must be one of the keys in allowedActions.
Return null for nextBestAction if none of them suits the lead.
Keep the summary to 120 words or fewer.
"""


class AiUnavailable(Exception):
    """Raised when the model cannot produce analysis."""


def load_openai_key() -> str:
    existing = os.environ.get("OPENAI_API_KEY", "").strip()
    if existing:
        return existing
    for path in (
        Path(__file__).resolve().parents[3] / ".env",
        Path(__file__).resolve().parents[2] / ".env",
    ):
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            raw = line.strip()
            if not raw or raw.startswith("#") or not raw.startswith("OPENAI_API_KEY"):
                continue
            _, _, value = raw.replace(":", "=", 1).partition("=")
            key = value.strip().strip('"').strip("'")
            if key:
                return key
    return ""


def allowed_actions(
    lead: dict[str, Any], activities: list[dict[str, Any]], activities_loaded: bool = True
) -> dict[str, str]:
    """Leave out first-contact steps unless the lead is known not to have been contacted."""
    status = str(lead.get("status") or "").strip().casefold()
    not_contacted = activities_loaded and not activities and status != "contacted"
    return {
        action_id: label
        for action_id, label in NEXT_ACTIONS.items()
        if not_contacted or action_id not in FIRST_CONTACT_ACTIONS
    }


def build_payload(
    lead: dict[str, Any], activities: list[dict[str, Any]], activities_loaded: bool = True
) -> dict[str, Any]:
    fields = redact_lead(lead)
    sources = {f"field:{key}": value for key, value in fields.items() if key != "id"}
    activity_sources = []
    for activity in activities:
        activity_id = activity.get("id")
        if not activity_id:
            continue
        source_id = f"activity:{activity_id}"
        sources[source_id] = activity.get("type") or activity.get("subject")
        activity_sources.append(
            {
                "id": activity_id,
                "type": activity.get("type"),
                "occurredAt": activity.get("occurredAt"),
                "subject": activity.get("subject"),
            }
        )
    return {
        "fields": fields,
        "activities": activity_sources,
        "sources": sources,
        "allowedActions": allowed_actions(lead, activities, activities_loaded),
    }


def _valid_statement(item: Any, sources: dict[str, Any]) -> dict[str, Any] | None:
    if not isinstance(item, dict):
        return None
    text = str(item.get("text") or "").strip()
    source_ids = item.get("sourceIds")
    if not text or not isinstance(source_ids, list) or not source_ids:
        return None
    if any(source_id not in sources for source_id in source_ids):
        return None
    cited_values = [str(sources[source_id]) for source_id in source_ids if sources[source_id]]
    if cited_values and not any(value.casefold() in text.casefold() for value in cited_values):
        missing_ok = any(sources[source_id] in (None, "") for source_id in source_ids)
        if not missing_ok:
            return None
    if not cited_values:
        lowered = text.casefold()
        if "missing" not in lowered and "not available" not in lowered and "no " not in lowered:
            return None
    return {"text": text, "sourceIds": source_ids}


def ground_output(raw: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
    sources = payload.get("sources") or {}
    summary = [
        statement
        for statement in (_valid_statement(item, sources) for item in raw.get("summary") or [])
        if statement is not None
    ]
    risks = [
        statement
        for statement in (_valid_statement(item, sources) for item in raw.get("risks") or [])
        if statement is not None
    ]
    action = raw.get("nextBestAction")
    grounded_action = None
    if isinstance(action, dict):
        action_id = action.get("actionId")
        reason = _valid_statement(
            {"text": action.get("reason"), "sourceIds": action.get("sourceIds")},
            sources,
        )
        if action_id in (payload.get("allowedActions") or {}) and reason is not None:
            grounded_action = {
                "actionId": action_id,
                "label": NEXT_ACTIONS[action_id],
                "reason": reason["text"],
                "sourceIds": reason["sourceIds"],
            }
    return {"summary": summary, "risks": risks, "nextBestAction": grounded_action}


class OpenAiClient:
    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        timeout: float = 30.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._api_key = api_key if api_key is not None else load_openai_key()
        self._model = model or os.environ.get("OPENAI_MODEL", DEFAULT_MODEL)
        self._timeout = timeout
        self._transport = transport

    def generate(self, payload: dict[str, Any]) -> dict[str, Any]:
        if not self._api_key:
            raise AiUnavailable("OpenAI key is not configured")
        body = {
            "model": self._model,
            "response_format": {"type": "json_object"},
            "max_completion_tokens": 800,
            "messages": [
                {"role": "system", "content": PROMPT},
                {"role": "user", "content": json.dumps(payload)},
            ],
        }
        try:
            with httpx.Client(timeout=self._timeout, transport=self._transport) as client:
                response = client.post(
                    OPENAI_URL,
                    headers={
                        "Authorization": f"Bearer {self._api_key}",
                        "Content-Type": "application/json",
                    },
                    json=body,
                )
        except httpx.HTTPError as exc:
            logger.info("OpenAI request failed")
            raise AiUnavailable("OpenAI could not be reached") from exc
        if response.status_code != 200:
            logger.info("OpenAI returned HTTP %s", response.status_code)
            raise AiUnavailable("OpenAI returned an error")
        try:
            content = response.json()["choices"][0]["message"]["content"]
            parsed = json.loads(content)
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise AiUnavailable("OpenAI returned an unreadable response") from exc
        if not isinstance(parsed, dict):
            raise AiUnavailable("OpenAI returned an unreadable response")
        return ground_output(parsed, payload)

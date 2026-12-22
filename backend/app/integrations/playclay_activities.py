"""PlayClay Activity Service adapter.

Contract source: PlayClay_Activity_Service.docx
GET https://ycf2a8ddeg.execute-api.ap-south-1.amazonaws.com/dev/playclay/activity

The document leaves activity record fields to be confirmed after a live call.
The mapper reads only fields observed on that service: _id, lead_id,
activity_type, start_date, start_time, created_date and description.
"""

from __future__ import annotations

import logging
from typing import Any

import httpx

from app.integrations.playclay_leads import TokenRejected, _text

logger = logging.getLogger(__name__)

SUCCESS_CODE = 1000
DEFAULT_BASE_URL = "https://ycf2a8ddeg.execute-api.ap-south-1.amazonaws.com"
DEFAULT_ACTIVITY_PATH = "/dev/playclay/activity"
PAGE_LIMIT = 100
MAX_PAGES = 50


class ActivitiesUnavailable(Exception):
    """Raised when the PlayClay activity service cannot be used."""


def map_activity(record: dict[str, Any], lead_id: str) -> dict[str, str | None] | None:
    activity_id = _text(record.get("_id"))
    if activity_id is None or record.get("is_deleted") is True:
        return None
    record_lead = _text(record.get("lead_id"))
    if record_lead is not None and record_lead != lead_id:
        return None
    start = _text(record.get("start_date"))
    clock = _text(record.get("start_time"))
    occurred = None
    if start and clock and "T" not in start:
        occurred = f"{start}T{clock}"
    elif start:
        occurred = start
    else:
        occurred = _text(record.get("created_date"))
    return {
        "id": activity_id,
        "type": _text(record.get("activity_type")),
        "occurredAt": occurred,
        "subject": _text(record.get("description")),
    }


class PlayClayActivitiesClient:
    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        path: str = DEFAULT_ACTIVITY_PATH,
        timeout: float = 5.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._url = f"{base_url.rstrip('/')}/{path.lstrip('/')}"
        self._timeout = timeout
        self._transport = transport

    def list_activities(self, token: str, org_id: str, lead_id: str) -> dict[str, Any]:
        activities: list[dict[str, str | None]] = []
        seen: set[str] = set()
        offset = 0
        total: int | None = None
        for _ in range(MAX_PAGES):
            records, page_total = self._get(
                token,
                {
                    "orgId": org_id,
                    "leadId": lead_id,
                    "offset": offset,
                    "limit": PAGE_LIMIT,
                    "includeTotal": "true",
                },
            )
            if total is None:
                total = page_total
            added = 0
            for record in records:
                mapped = map_activity(record, lead_id)
                if mapped is None or mapped["id"] in seen:
                    continue
                seen.add(str(mapped["id"]))
                activities.append(mapped)
                added += 1
            offset += len(records)
            if added == 0 or len(records) < PAGE_LIMIT:
                break
            if total is not None and offset >= total:
                break
        return {"activities": activities, "total": total}

    def _get(
        self, token: str, params: dict[str, str | int]
    ) -> tuple[list[dict[str, Any]], int | None]:
        headers = {
            "accept": "application/json, text/plain, */*",
            "content-type": "application/json",
            "authorization": token,
        }
        try:
            with httpx.Client(timeout=self._timeout, transport=self._transport) as client:
                response = client.get(self._url, params=params, headers=headers)
        except httpx.TimeoutException as exc:
            raise ActivitiesUnavailable("PlayClay activity service timed out") from exc
        except httpx.HTTPError as exc:
            raise ActivitiesUnavailable("PlayClay activity service could not be reached") from exc

        if response.status_code in (401, 403):
            logger.info("PlayClay activity service rejected the session token")
            raise TokenRejected()
        if response.status_code != 200:
            logger.info("PlayClay activity service returned HTTP %s", response.status_code)
            raise ActivitiesUnavailable("PlayClay activity service returned an error")

        try:
            payload = response.json()
        except ValueError as exc:
            raise ActivitiesUnavailable(
                "PlayClay activity service returned a response that is not JSON"
            ) from exc

        if not isinstance(payload, dict) or payload.get("statusCode") != SUCCESS_CODE:
            status_code = payload.get("statusCode") if isinstance(payload, dict) else None
            logger.info("PlayClay activity request was not successful statusCode=%s", status_code)
            raise ActivitiesUnavailable("PlayClay activity service reported an error")

        records = payload.get("records")
        if not isinstance(records, list):
            raise ActivitiesUnavailable("PlayClay activity service returned no records list")

        total = payload.get("total")
        if isinstance(total, bool) or not isinstance(total, int):
            total = None
        return [record for record in records if isinstance(record, dict)], total

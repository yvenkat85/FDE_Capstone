"""PlayClay Leads List API adapter.

Contract source: PlayClay_Leads_List_API_Service.docx
GET https://ycf2a8ddeg.execute-api.ap-south-1.amazonaws.com/dev/playclay/leads
"""

from __future__ import annotations

import logging
from typing import Any

import httpx

logger = logging.getLogger(__name__)

SUCCESS_CODE = 1000
DEFAULT_BASE_URL = "https://ycf2a8ddeg.execute-api.ap-south-1.amazonaws.com"
DEFAULT_LEADS_PATH = "/dev/playclay/leads"
DEFAULT_LIMIT = 30


class TokenRejected(Exception):
    """Raised when PlayClay rejects the session token."""


class LeadsUnavailable(Exception):
    """Raised when the PlayClay leads service cannot be used."""


def _text(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _owner_name(record: dict[str, Any]) -> str | None:
    owners = record.get("owner")
    if isinstance(owners, list):
        for item in owners:
            if isinstance(item, dict):
                name = _text(item.get("owner_name"))
                if name:
                    return name
    return _text(record.get("ownerName"))


def map_lead(record: dict[str, Any]) -> dict[str, str | None] | None:
    lead_id = _text(record.get("_id"))
    if lead_id is None:
        return None
    if record.get("is_deleted") is True:
        return None
    name = _text(record.get("lead_name"))
    if name is None:
        parts = [
            _text(record.get("first_name")),
            _text(record.get("middle_name")),
            _text(record.get("last_name")),
        ]
        name = " ".join(part for part in parts if part) or None
    return {
        "id": lead_id,
        "name": name,
        "company": _text(record.get("company")),
        "email": _text(record.get("email")),
        "phone": _text(record.get("phone")) or _text(record.get("mobile_phone")),
        "source": _text(record.get("enquiry_source")) or _text(record.get("lead_source")),
        "status": _text(record.get("lead_status")),
        "owner": _owner_name(record),
        "createdDate": _text(record.get("created_date")),
        "lastModified": _text(record.get("lastModified")),
        "firstName": _text(record.get("first_name")),
        "lastName": _text(record.get("last_name")),
        "industry": _text(record.get("industry")),
        "title": _text(record.get("title")) or _text(record.get("designation")),
        "rating": _text(record.get("rating")),
    }


class LeadNotFound(Exception):
    """Raised when PlayClay does not return the requested lead."""


class PlayClayLeadsClient:
    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        path: str = DEFAULT_LEADS_PATH,
        timeout: float = 5.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._url = f"{base_url.rstrip('/')}/{path.lstrip('/')}"
        self._timeout = timeout
        self._transport = transport

    def list_leads(
        self,
        token: str,
        org_id: str,
        offset: int = 0,
        limit: int = DEFAULT_LIMIT,
    ) -> dict[str, Any]:
        records, total = self._get(
            token,
            {
                "orgId": org_id,
                "offset": offset,
                "limit": limit,
                "includeTotal": "true",
            },
        )
        leads = [
            mapped
            for mapped in (map_lead(record) for record in records)
            if mapped is not None
        ]
        return {"leads": leads, "total": total, "offset": offset, "limit": limit}

    def get_lead(self, token: str, org_id: str, lead_id: str) -> dict[str, str | None]:
        records, _total = self._get(
            token,
            {"orgId": org_id, "offset": 0, "limit": 1, "leadId": lead_id},
        )
        for record in records:
            mapped = map_lead(record)
            if mapped is not None and mapped["id"] == lead_id:
                return mapped
        raise LeadNotFound()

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
            raise LeadsUnavailable("PlayClay leads service timed out") from exc
        except httpx.HTTPError as exc:
            raise LeadsUnavailable("PlayClay leads service could not be reached") from exc

        if response.status_code in (401, 403):
            logger.info("PlayClay leads service rejected the session token")
            raise TokenRejected()
        if response.status_code != 200:
            logger.info("PlayClay leads service returned HTTP %s", response.status_code)
            raise LeadsUnavailable("PlayClay leads service returned an error")

        try:
            payload = response.json()
        except ValueError as exc:
            raise LeadsUnavailable(
                "PlayClay leads service returned a response that is not JSON"
            ) from exc

        if not isinstance(payload, dict) or payload.get("statusCode") != SUCCESS_CODE:
            status_code = payload.get("statusCode") if isinstance(payload, dict) else None
            logger.info("PlayClay leads request was not successful statusCode=%s", status_code)
            raise LeadsUnavailable("PlayClay leads service reported an error")

        records = payload.get("records")
        if not isinstance(records, list):
            raise LeadsUnavailable("PlayClay leads service returned no records list")

        total = payload.get("total")
        if isinstance(total, bool) or not isinstance(total, int):
            total = None
        return [record for record in records if isinstance(record, dict)], total

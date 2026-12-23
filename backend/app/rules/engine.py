"""ICP Fit and data completeness rules.

ICP source: ICP rules- Lead Analysis Fit.docx, rules version v1.0.
Completeness fields confirmed for this project: email, enquiry source,
rating, company name and status.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

RULES_VERSION = "v1.0"

COMPLETENESS_FIELDS = (
    ("email", "Email"),
    ("source", "Enquiry source"),
    ("rating", "Rating"),
    ("company", "Company name"),
    ("status", "Status"),
)

ICP_CRITERIA = (
    {
        "name": "Industry",
        "field": "industry",
        "weight": 25,
        "match": {
            "wholesale/distribution",
            "manufacturing",
            "professional services",
            "financial services",
            "technology",
        },
        "partial": {"retail", "healthcare", "education"},
        "noMatch": {"government", "non-profit", "personal/individual"},
    },
    {
        "name": "Buyer role",
        "field": "title",
        "weight": 25,
        "match": {"owner", "ceo", "director", "vp", "head of sales", "cio/it head"},
        "partial": {"sales manager", "it manager", "operations manager"},
        "noMatch": {"executive", "intern", "student", "consultant"},
    },
    {
        "name": "Lead source",
        "field": "source",
        "weight": 20,
        "match": {"referral", "partner", "demo request"},
        "partial": {"webinar", "trade show", "web form"},
        "noMatch": {"purchased list", "cold call"},
    },
    {
        "name": "Engagement status",
        "field": "status",
        "weight": 15,
        "match": {"working", "contacted"},
        "partial": {"open/new", "open", "new"},
        "noMatch": {"unqualified", "not interested"},
    },
    {
        "name": "Lead rating",
        "field": "rating",
        "weight": 15,
        "match": {"hot"},
        "partial": {"warm"},
        "noMatch": {"cold"},
    },
)


def _text(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _norm(value: str) -> str:
    return " ".join(value.casefold().split())


def _rule_text(criterion: dict[str, Any]) -> str:
    values = sorted(str(item) for item in criterion["match"])
    return ", ".join(item[:1].upper() + item[1:] for item in values)


def _result_for(criterion: dict[str, Any], value: str | None) -> str:
    if value is None:
        return "Not available"
    key = _norm(value)
    if key in criterion["match"]:
        return "Match"
    if key in criterion["partial"]:
        return "Partial match"
    return "No match"


def _points(result: str, weight: int) -> float | None:
    if result == "Match":
        return float(weight)
    if result == "Partial match":
        return weight * 0.5
    if result == "No match":
        return 0.0
    return None


def assess_fit(lead: dict[str, Any]) -> dict[str, Any]:
    criteria: list[dict[str, Any]] = []
    earned = 0.0
    assessed_weight = 0
    assessed_count = 0
    for criterion in ICP_CRITERIA:
        value = _text(lead.get(criterion["field"]))
        result = _result_for(criterion, value)
        points = _points(result, criterion["weight"])
        criteria.append(
            {
                "name": criterion["name"],
                "field": criterion["field"],
                "value": value,
                "result": result,
                "weight": criterion["weight"],
                "rule": _rule_text(criterion),
            }
        )
        if points is None:
            continue
        earned += points
        assessed_weight += criterion["weight"]
        assessed_count += 1

    if assessed_count < 3 or assessed_weight == 0:
        return {
            "rulesVersion": RULES_VERSION,
            "score": None,
            "label": "Not enough data to assess fit",
            "criteria": criteria,
        }

    score = round((earned / assessed_weight) * 100, 1)
    if score >= 70:
        label = "Strong fit"
    elif score >= 40:
        label = "Medium fit"
    else:
        label = "Weak fit"
    return {
        "rulesVersion": RULES_VERSION,
        "score": score,
        "label": label,
        "criteria": criteria,
    }


def _lead_age_days(created: str | None) -> int | None:
    if created is None:
        return None
    try:
        parsed = datetime.fromisoformat(created.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    delta = datetime.now(UTC) - parsed.astimezone(UTC)
    return max(0, delta.days)


def assess_snapshot(lead: dict[str, Any]) -> dict[str, Any]:
    missing: list[str] = []
    filled = 0
    values: dict[str, str | None] = {}
    for field, label in COMPLETENESS_FIELDS:
        value = _text(lead.get(field))
        values[field] = value
        if value is None:
            missing.append(label)
        else:
            filled += 1
    return {
        "name": _text(lead.get("name")),
        "title": _text(lead.get("title")),
        "company": values["company"],
        "status": _text(lead.get("status")),
        "source": _text(lead.get("source")),
        "owner": _text(lead.get("owner")),
        "industry": _text(lead.get("industry")),
        "leadAgeDays": _lead_age_days(_text(lead.get("createdDate"))),
        "completenessPercent": int((filled / len(COMPLETENESS_FIELDS)) * 100),
        "missingFields": missing,
        "email": values["email"],
        "rating": values["rating"],
        "completenessFieldCount": len(COMPLETENESS_FIELDS),
    }

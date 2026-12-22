from app.rules.engine import RULES_VERSION, assess_fit, assess_snapshot


def _lead(**overrides) -> dict:
    lead = {
        "id": "lead-complete",
        "name": "Rep Lead",
        "company": "Example Co",
        "email": "lead.one@example.test",
        "source": "Webinar",
        "status": "Working",
        "owner": "Rep One",
        "createdDate": "2026-12-15T15:18:33.597Z",
        "industry": "Manufacturing",
        "title": "Sales Manager",
        "rating": None,
    }
    lead.update(overrides)
    return lead


def test_worked_example_scores_strong_fit_and_leaves_out_missing_rating() -> None:
    fit = assess_fit(_lead())

    assert fit["rulesVersion"] == RULES_VERSION
    assert fit["score"] == 73.5
    assert fit["label"] == "Strong fit"
    rating = next(item for item in fit["criteria"] if item["name"] == "Lead rating")
    assert rating["result"] == "Not available"
    assert rating["value"] is None
    industry = next(item for item in fit["criteria"] if item["name"] == "Industry")
    assert industry["result"] == "Match"
    assert industry["value"] == "Manufacturing"


def test_r2_ac2_same_lead_and_version_give_identical_fit() -> None:
    lead = _lead()
    assert assess_fit(lead) == assess_fit(lead)


def test_r2_ac3_missing_icp_field_is_not_available() -> None:
    fit = assess_fit(_lead(industry=None, title=""))
    results = {item["name"]: item["result"] for item in fit["criteria"]}
    assert results["Industry"] == "Not available"
    assert results["Buyer role"] == "Not available"


def test_unlisted_value_is_no_match() -> None:
    fit = assess_fit(_lead(source="Email", status="New", rating="Hot"))
    results = {item["name"]: item for item in fit["criteria"]}
    assert results["Lead source"]["result"] == "No match"
    assert results["Engagement status"]["result"] == "Partial match"
    assert results["Lead rating"]["result"] == "Match"


def test_fewer_than_three_criteria_is_not_enough_data() -> None:
    fit = assess_fit(
        _lead(industry=None, title=None, source=None, status="Working", rating=None)
    )
    assert fit["label"] == "Not enough data to assess fit"
    assert fit["score"] is None


def test_r3b_ac1_missing_completeness_fields_are_named_and_below_100() -> None:
    snapshot = assess_snapshot(_lead(email=None, rating=None))
    assert snapshot["completenessPercent"] < 100
    assert snapshot["missingFields"] == ["Email", "Rating"]
    assert snapshot["email"] is None
    assert snapshot["rating"] is None


def test_r3b_ac2_all_completeness_fields_filled_is_100() -> None:
    snapshot = assess_snapshot(_lead(rating="Warm"))
    assert snapshot["completenessPercent"] == 100
    assert snapshot["missingFields"] == []


def test_la12_snapshot_uses_source_values_and_leaves_missing_fields_empty() -> None:
    snapshot = assess_snapshot(_lead(owner=None, source=None))
    assert snapshot["status"] == "Working"
    assert snapshot["source"] is None
    assert snapshot["owner"] is None
    assert snapshot["leadAgeDays"] is not None

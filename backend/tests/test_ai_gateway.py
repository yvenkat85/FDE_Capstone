import json

import httpx
import pytest
from app.ai.gateway import (
    NEXT_ACTIONS,
    AiUnavailable,
    OpenAiClient,
    build_payload,
    ground_output,
    load_openai_key,
)
from app.ai.redact import redact_lead


def test_nfr3_payload_omits_personal_data_and_title_with_company() -> None:
    payload = build_payload(
        {
            "id": "lead-complete",
            "name": "Rep Lead",
            "email": "lead.one@example.test",
            "phone": "90000 10001",
            "company": "Example Co",
            "title": "Sales Manager",
            "status": "Working",
            "source": "Webinar",
            "industry": "Manufacturing",
            "rating": None,
            "owner": "Rep One",
        },
        [{"id": "activity-1", "type": "Call", "occurredAt": "2026-12-16", "subject": "Intro call"}],
    )
    encoded = str(payload)
    assert "Rep Lead" not in encoded
    assert "lead.one@example.test" not in encoded
    assert "90000 10001" not in encoded
    assert "Example Co" not in encoded
    assert payload["fields"]["title"] == "Sales Manager"
    assert "company" not in payload["fields"]


def test_r5_ac2_unlinkable_statement_is_dropped() -> None:
    payload = build_payload({"status": "Working", "source": "Webinar"}, [])
    grounded = ground_output(
        {
            "summary": [
                {"text": "Status is Working.", "sourceIds": ["field:status"]},
                {"text": "The lead is ready to buy.", "sourceIds": ["field:budget"]},
            ],
            "risks": [],
            "nextBestAction": None,
        },
        payload,
    )
    assert [item["text"] for item in grounded["summary"]] == ["Status is Working."]


def test_r5_ac3_fact_not_in_source_data_is_dropped() -> None:
    payload = build_payload({"status": "Working"}, [])
    grounded = ground_output(
        {
            "summary": [
                {"text": "Budget is 50000.", "sourceIds": ["field:status"]},
            ],
            "risks": [],
            "nextBestAction": None,
        },
        payload,
    )
    assert grounded["summary"] == []


def test_next_action_must_come_from_the_closed_list() -> None:
    payload = build_payload({"status": "Working"}, [])
    grounded = ground_output(
        {
            "summary": [],
            "risks": [],
            "nextBestAction": {
                "actionId": "invented_action",
                "reason": "Status is Working.",
                "sourceIds": ["field:status"],
            },
        },
        payload,
    )
    assert grounded["nextBestAction"] is None
    assert "call_first_contact" in NEXT_ACTIONS


@pytest.mark.parametrize("action_id", ["call_first_contact", "email_introduction"])
@pytest.mark.parametrize(
    ("status", "activities", "activities_loaded", "offered"),
    [
        ("Working", [], True, True),
        ("Working", [{"id": "activity-1", "type": "Call"}], True, False),
        ("Contacted", [], True, False),
        ("Working", [], False, False),
    ],
)
def test_first_contact_step_needs_a_lead_not_contacted_yet(
    action_id: str, status: str, activities: list, activities_loaded: bool, offered: bool
) -> None:
    payload = build_payload({"status": status}, activities, activities_loaded)
    grounded = ground_output(
        {
            "nextBestAction": {
                "actionId": action_id,
                "reason": f"Status is {status}.",
                "sourceIds": ["field:status"],
            },
        },
        payload,
    )
    assert (action_id in payload["allowedActions"]) is offered
    assert (grounded["nextBestAction"] is not None) is offered
    assert "re_engage" in payload["allowedActions"]


def test_redact_lead_strips_name_email_and_phone() -> None:
    redacted = redact_lead(
        {"name": "Rep Lead", "email": "a@example.test", "phone": "1", "status": "New"}
    )
    assert "name" not in redacted
    assert "email" not in redacted
    assert "phone" not in redacted
    assert redacted["status"] == "New"


def test_missing_field_statement_is_kept() -> None:
    payload = build_payload({"status": "Working", "rating": None}, [])
    grounded = ground_output(
        {
            "summary": [{"text": "Rating is missing.", "sourceIds": ["field:rating"]}],
            "risks": ["not-a-statement"],
            "nextBestAction": {
                "actionId": "call_first_contact",
                "reason": "Status is Working.",
                "sourceIds": ["field:status"],
            },
        },
        payload,
    )
    assert grounded["summary"][0]["text"] == "Rating is missing."
    assert grounded["risks"] == []
    assert grounded["nextBestAction"]["actionId"] == "call_first_contact"


def test_load_openai_key_reads_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "test-openai-key")
    assert load_openai_key() == "test-openai-key"


def test_load_openai_key_reads_backend_env_file(
    monkeypatch: pytest.MonkeyPatch, tmp_path
) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("OPENAI_API_KEY=file-openai-key\nOPENAI_MODEL=gpt-5.1\n", encoding="utf-8")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setattr("app.env.ENV_PATH", env_file)
    assert load_openai_key() == "file-openai-key"


def _openai_client(handler) -> OpenAiClient:
    return OpenAiClient(
        api_key="test-openai-key",
        model="gpt-5.1",
        transport=httpx.MockTransport(handler),
    )


def test_openai_client_grounds_a_successful_response() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        assert body["model"] == "gpt-5.1"
        assert "test-openai-key" not in request.content.decode()
        content = {
            "summary": [{"text": "Status is Working.", "sourceIds": ["field:status"]}],
            "risks": [],
            "nextBestAction": None,
        }
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": json.dumps(content)}}]},
        )

    payload = build_payload({"status": "Working"}, [])
    result = _openai_client(handler).generate(payload)
    assert result["summary"][0]["sourceIds"] == ["field:status"]


def test_openai_client_requires_a_key() -> None:
    client = OpenAiClient(api_key="", model="gpt-5.1")
    with pytest.raises(AiUnavailable):
        client.generate({"fields": {}, "activities": [], "sources": {}})


def test_openai_client_handles_http_and_unreadable_errors() -> None:
    payload = build_payload({"status": "Working"}, [])

    def failed(request: httpx.Request) -> httpx.Response:
        return httpx.Response(500, json={"error": {"code": "server_error"}})

    with pytest.raises(AiUnavailable):
        _openai_client(failed).generate(payload)

    def unreadable(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"choices": []})

    with pytest.raises(AiUnavailable):
        _openai_client(unreadable).generate(payload)

    def not_object(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"choices": [{"message": {"content": "[]"}}]})

    with pytest.raises(AiUnavailable):
        _openai_client(not_object).generate(payload)

    def unreachable(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("offline", request=request)

    with pytest.raises(AiUnavailable):
        _openai_client(unreachable).generate(payload)

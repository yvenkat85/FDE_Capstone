from pathlib import Path

WORKFLOW = Path(__file__).resolve().parents[2] / ".github" / "workflows" / "ci.yml"


def test_ci_workflow_runs_frontend_and_backend_checks_without_deploy() -> None:
    text = WORKFLOW.read_text(encoding="utf-8")
    lowered = text.lower()

    assert "actions/setup-node" in text
    assert "actions/setup-python" in text
    assert "npm run lint" in text
    assert "npm test" in text
    assert "npm run build" in text
    assert "ruff check" in text
    assert "pytest" in text
    assert "compileall" in text
    assert "deploy" not in lowered
    assert "aws" not in lowered

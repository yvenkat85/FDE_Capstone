from pathlib import Path

WORKFLOW = Path(__file__).resolve().parents[2] / ".github" / "workflows" / "ci.yml"


def test_ci_workflow_tests_and_builds_before_deploying_to_pages() -> None:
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
    assert "needs: [test-frontend, test-backend]" in text
    assert "needs: build" in text
    assert "actions/deploy-pages" in text
    assert "aws" not in lowered

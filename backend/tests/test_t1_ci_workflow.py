from pathlib import Path

WORKFLOW = Path(__file__).resolve().parents[2] / ".github" / "workflows" / "ci.yml"


def test_ci_workflow_tests_and_builds_before_deploying() -> None:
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
    assert "needs: deploy-backend" in text
    assert "actions/deploy-pages" in text
    assert "secrets.RENDER_DEPLOY_HOOK_URL" in text
    assert "onrender.com/deploy" not in lowered  # the hook address is a secret
    assert "aws" not in lowered

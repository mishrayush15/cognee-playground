from fastapi.testclient import TestClient

from app.main import app
from app.services.github import parse_repo_url


client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_parse_github_url():
    repo = parse_repo_url("https://github.com/openai/codex")
    assert repo.owner == "openai"
    assert repo.repo == "codex"
    assert repo.dataset == "codeatlas:openai-codex"


def test_parse_github_shorthand():
    repo = parse_repo_url("owner/project")
    assert repo.owner == "owner"
    assert repo.repo == "project"

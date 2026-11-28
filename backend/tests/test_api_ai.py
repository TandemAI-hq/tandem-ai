"""Only the "no API key" behaviour is tested. The real AI calls are never run here."""

import pytest

from app import config
from tests.conftest import login


@pytest.fixture(autouse=True)
def no_api_key(monkeypatch):
    monkeypatch.setattr(config, "ANTHROPIC_API_KEY", "")


def test_status_reports_disabled_without_a_key(client):
    login(client, "client1@aifreelance.test")
    assert client.get("/api/ai/status").json() == {"enabled": False}


def test_status_reports_enabled_with_a_key(client, monkeypatch):
    monkeypatch.setattr(config, "ANTHROPIC_API_KEY", "placeholder-key")
    login(client, "client1@aifreelance.test")
    assert client.get("/api/ai/status").json() == {"enabled": True}


def test_ai_routes_answer_503_without_a_key(client):
    login(client, "client1@aifreelance.test")
    draft = client.post("/api/ai/draft-project", json={"idea": "A chatbot for my shop"})
    assert draft.status_code == 503
    assert draft.json()["detail"] == "AI features are not configured"

    explain = client.post("/api/ai/explain-match", json={"project_id": 9, "freelancer_id": 2})
    assert explain.status_code == 503


def test_freelancer_cannot_draft_projects(client):
    login(client, "freelancer1@aifreelance.test")
    assert client.post("/api/ai/draft-project", json={"idea": "x"}).status_code == 403
    assert client.post("/api/ai/explain-match", json={"project_id": 9, "freelancer_id": 2}).status_code == 403


def test_explain_match_checks_ownership_before_calling_the_ai(client, monkeypatch):
    monkeypatch.setattr(config, "ANTHROPIC_API_KEY", "placeholder-key")
    login(client, "client2@aifreelance.test")           # project 9 belongs to client 1
    assert client.post("/api/ai/explain-match", json={"project_id": 9, "freelancer_id": 2}).status_code == 403
    assert client.post("/api/ai/explain-match", json={"project_id": 9999, "freelancer_id": 2}).status_code == 404


def test_blank_idea_is_rejected_before_calling_the_ai(client, monkeypatch):
    monkeypatch.setattr(config, "ANTHROPIC_API_KEY", "placeholder-key")
    login(client, "client1@aifreelance.test")
    assert client.post("/api/ai/draft-project", json={"idea": "   "}).status_code == 400

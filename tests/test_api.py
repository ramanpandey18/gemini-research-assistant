# tests/test_api.py — automated tests. Run from repo root:
#   python -m pytest tests/ -q
# Fully offline: Gemini disabled (mock nodes), search mocked, tmp SQLite DB.
from app.core.config import settings


def test_health_without_key(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["gemini_configured"] is False
    assert body["model"] == settings.gemini_model


def test_root_health_alias(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_root_serves_ui(client):
    res = client.get("/")
    assert res.status_code == 200
    assert "text/html" in res.headers["content-type"]


def test_research_mock_flow(client):
    res = client.post("/api/research", json={"query": "What is LangGraph?"})
    assert res.status_code == 200
    body = res.json()

    assert body["query"] == "What is LangGraph?"
    assert "Mock summary" in body["summary"]
    assert "[1]" in body["final_answer"]
    assert body["id"] >= 1
    assert body["created_at"]

    assert len(body["citations"]) == 2
    assert body["citations"][0] == {
        "index": 1,
        "title": "LangGraph Documentation",
        "url": "https://langchain-ai.github.io/langgraph/",
    }
    assert len(body["documents"]) == 2


def test_research_validation(client):
    assert client.post("/api/research", json={"query": "ab"}).status_code == 422
    assert client.post("/api/research", json={}).status_code == 422


def test_research_is_persisted_in_history(client):
    created = client.post("/api/research", json={"query": "What is LangGraph?"}).json()

    listing = client.get("/api/history").json()
    assert listing["total"] == 1
    assert listing["items"][0]["id"] == created["id"]
    assert listing["items"][0]["query"] == "What is LangGraph?"

    fetched = client.get(f"/api/history/{created['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["summary"] == created["summary"]

    assert client.get("/api/history/9999").status_code == 404


def test_history_delete_and_clear(client):
    first = client.post("/api/research", json={"query": "What is LangGraph?"}).json()

    deleted = client.delete(f"/api/history/{first['id']}")
    assert deleted.status_code == 200
    assert deleted.json() == {"deleted": first["id"]}
    assert client.get(f"/api/history/{first['id']}").status_code == 404
    assert client.delete(f"/api/history/{first['id']}").status_code == 404

    client.post("/api/research", json={"query": "What is FastAPI?"})
    assert client.get("/api/history").json()["total"] == 1

    cleared = client.delete("/api/history")
    assert cleared.status_code == 200
    assert cleared.json() == {"cleared": True}
    assert client.get("/api/history").json()["total"] == 0


def test_research_stream_mock(client):
    res = client.get("/api/research/stream", params={"q": "What is LangGraph?"})
    assert res.status_code == 200
    assert "text/event-stream" in res.headers["content-type"]
    assert "[DONE]" in res.text
    assert "Mock summary" in res.text

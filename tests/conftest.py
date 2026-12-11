# tests/conftest.py — isolated fixtures: tmp SQLite DB, no Gemini key, fake search.
import pytest
from fastapi.testclient import TestClient

from app.core import storage
from app.core.config import settings
from app.main import app


FAKE_RESULTS = [
    {
        "title": "LangGraph Documentation",
        "href": "https://langchain-ai.github.io/langgraph/",
        "body": "LangGraph is a library for building stateful, multi-actor LLM applications.",
    },
    {
        "title": "FastAPI Documentation",
        "href": "https://fastapi.tiangolo.com/",
        "body": "FastAPI is a modern Python web framework for building APIs.",
    },
]


@pytest.fixture()
def client(tmp_path, monkeypatch):
    """TestClient with a throwaway DB, Gemini disabled (mock mode),
    and DuckDuckGo search replaced by canned results — fully offline."""
    db_file = tmp_path / "history.db"
    monkeypatch.setattr(storage, "DB_PATH", db_file)
    monkeypatch.setattr(settings, "db_path", str(db_file))
    monkeypatch.setattr(settings, "google_api_key", "")
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)

    monkeypatch.setattr(
        "app.agents.nodes._ddg_search",
        lambda query, max_results: FAKE_RESULTS[:max_results],
    )

    storage.init_db()
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client

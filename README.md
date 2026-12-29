# AI model inventory

- Chat, summarization, fact-checking, and citation generation: Google Gemini `gemini-3.5-flash-lite` by default (configurable with `GEMINI_MODEL`).
- Embeddings, reranking, and separate tool-calling model: none; DuckDuckGo search is application code.

# Gemini Research Assistant — (Sequential)

**Stack:** LangGraph + FastAPI + Gemini (configurable via `GEMINI_MODEL`, default `gemini-3.5-flash-lite`) + DuckDuckGo (`ddgs`) + SQLite history + minimal UI

## Graph

`START -> search (DuckDuckGo) -> summarize (Gemini Flash) -> cite (Gemini Flash) -> END`

## Run

```bash
pip install -r requirements.txt
# set key
echo GOOGLE_API_KEY=your_key > .env
uvicorn app.main:app --reload --port 8000
```

Open http://localhost:8000 → UI, http://localhost:8000/docs → Swagger.

Without key: mock mode still works (search real, summarize/cite mocked).

## Tests

```bash
python -m pytest tests/ -q
```

Automated tests run fully offline — Gemini disabled (mock nodes), DuckDuckGo search replaced with canned results, and a throwaway SQLite DB per test (`tests/conftest.py`). They cover health, the mock research flow (summary/citations), input validation, history persistence/CRUD, and the SSE stream terminator.

## Endpoints

- POST /api/research
- GET /api/research/stream?q=...
- GET /api/history
- GET /api/history/{id}
- DELETE /api/history/{id}
- GET /api/health

## Storage

SQLite at `data/history.db` — every question saved with summary, answer, citations, docs, timestamp.

## Systems used

- Python 3.11
- FastAPI
- Uvicorn
- Pydantic / pydantic-settings
- LangGraph
- LangChain / langchain-core
- Gemini chat model
- DuckDuckGo (`ddgs`) web search
- SQLite (aiosqlite)
- SSE (sse-starlette)
- HTML / CSS / JavaScript (minimal UI)
- pytest / httpx

Not used here: embeddings/vector DB (web-search summarisation, not vector RAG), MCP, Docker.

## Run & test (short)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # add GOOGLE_API_KEY (mock mode works without)
uvicorn app.main:app --reload --port 8000
```

```bash
curl http://localhost:8000/api/health
curl -X POST http://localhost:8000/api/research -H "Content-Type: application/json" \
  -d '{"query":"What is LangGraph?"}'   # flow: search -> summarize -> cite
python -m pytest tests/ -q
```

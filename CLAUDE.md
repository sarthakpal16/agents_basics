# CLAUDE.md

Guidance for working in this repo.

## What this is

A terminal "Second Brain" agent: a tool-using conversational assistant on the
Anthropic Claude API with a personal RAG knowledge base (ChromaDB + OpenAI
embeddings) and persistent conversation memory. It's a learning project — favor
clarity over cleverness.

## Run

```bash
source venv/bin/activate
pip install -r requirements.txt   # first time
cp .env.example .env              # first time, then add keys
python main.py
```

Requires three keys in `.env`: `ANTHROPIC_API_KEY`, `OPEN_AI_API_KEY`,
`TAVILY_API_KEY`. There is no test suite yet; verify changes by running the
chat loop.

## Architecture

The flow is: `main.py` (chat loop) → `agent/loop.py:run_agent` (the agentic
loop) → Claude decides to call tools → `tools/` functions run → results feed
back until Claude returns `end_turn`.

- **config.py** — single source of truth for env keys, paths, model IDs, and
  RAG settings. Everything imports from here; do NOT call `load_dotenv()` or
  `os.getenv()` anywhere else.
- **agent/** — `loop.py` (the call-tool-repeat loop, capped at 10 iterations),
  `prompts.py` (SYSTEM_PROMPT).
- **tools/** — one module per domain: `web.py`, `weather.py`, `calculator.py`,
  `knowledge.py`. `__init__.py` assembles `TOOLS` (name→callable) and
  `TOOL_SCHEMAS` (what Claude sees).
- **memory/** — `store.py`: conversation history persisted to
  `data/memory.json` after every turn, reloaded on startup.
- **rag/** — `ingestion.py` (read files/URLs → chunk), `vector_store.py`
  (embed + store + search via ChromaDB in `data/chroma_db/`).
- **data/** — all runtime state (gitignored). **docs/** — sample docs.

## Conventions

- **Adding a tool:** create the function in the right `tools/` module (or a new
  one), then add it to both `TOOLS` and `TOOL_SCHEMAS` in `tools/__init__.py`.
  Tool functions take simple kwargs and return a **string** (the loop slices
  `result[:200]` for logging and sends the full string back to Claude).
- **Tool errors** are caught and returned as strings, never raised — the agent
  reasons over the error text.
- **New config** (paths, model names, constants) goes in `config.py`, not
  inline.
- Model IDs live only in `config.py` (`CHAT_MODEL`, `EMBEDDING_MODEL`). Keep
  `CHAT_MODEL` on the latest Opus.
- Never write runtime state outside `data/`; never commit `.env` or `data/`.

## Gotchas

- Importing `tools` (or `tools.knowledge`) instantiates a `VectorStore`, which
  opens ChromaDB — cheap but not free, and it prints a startup line.
- `calculator.calculate` uses `eval` guarded by a character allowlist. Keep the
  allowlist if you touch it.
- `memory.json` is disposable chat history; deleting it just starts a fresh
  conversation.

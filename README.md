# Second Brain Agent

A tool-using conversational agent built on the Anthropic Claude API, with a
personal RAG knowledge base (ChromaDB + OpenAI embeddings) and persistent
conversation memory.

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env   # then fill in your API keys
```

## Run

```bash
python main.py
```

Then chat. Things to try:

- `ingest this file: ./docs/notes.txt`
- `ingest this url: https://en.wikipedia.org/wiki/Retrieval-augmented_generation`
- `what documents do I have?`
- `what does my knowledge base say about X?`
- `search the web for X`
- `what is the weather in Seattle?`

Commands: `quit` to exit · `clear` to wipe memory · `memory` to see history.

## Layout

```
config.py        # central env vars, paths, and constants
main.py          # CLI chat loop
agent/           # the agentic loop + system prompt
  loop.py        #   run_agent() — call Claude, run tools, repeat
  prompts.py     #   SYSTEM_PROMPT
tools/           # tools exposed to Claude
  web.py         #   search_web, read_webpage
  weather.py     #   get_weather
  calculator.py  #   calculate
  knowledge.py   #   ingest / search / list documents (RAG)
  __init__.py    #   TOOLS registry + TOOL_SCHEMAS
memory/          # persistent conversation history
  store.py       #   load / save / clear / summarize
rag/             # the retrieval-augmented-generation subsystem
  ingestion.py   #   read files/URLs -> chunk
  vector_store.py#   embed + store + search (ChromaDB)
data/            # runtime state (gitignored): chroma_db/, memory.json
docs/            # sample documents to ingest
```

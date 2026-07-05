# config.py
#
# Single source of truth for environment variables, paths, and constants.
# Every other module imports from here instead of reading os.environ directly.

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# ─────────────────────────────────────────
# API KEYS
# ─────────────────────────────────────────

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
OPENAI_API_KEY    = os.getenv("OPEN_AI_API_KEY")
TAVILY_API_KEY    = os.getenv("TAVILY_API_KEY")

# ─────────────────────────────────────────
# PATHS — all runtime state lives under data/
# ─────────────────────────────────────────

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR     = PROJECT_ROOT / "data"
CHROMA_DIR   = DATA_DIR / "chroma_db"
MEMORY_FILE  = DATA_DIR / "memory.json"

# Make sure the data directory exists before anything tries to write to it.
DATA_DIR.mkdir(parents=True, exist_ok=True)

# ─────────────────────────────────────────
# MODELS
# ─────────────────────────────────────────

CHAT_MODEL      = "claude-opus-4-8"
EMBEDDING_MODEL = "text-embedding-3-small"

# ─────────────────────────────────────────
# RAG SETTINGS
# ─────────────────────────────────────────

COLLECTION_NAME = "second_brain"
CHUNK_SIZE      = 500   # Max words per chunk
CHUNK_OVERLAP   = 50    # Words shared between adjacent chunks

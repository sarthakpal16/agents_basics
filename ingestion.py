# ingestion.py

import os
from vector_store import VectorStore

# ─────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────

CHUNK_SIZE    = 500   # Max words per chunk
CHUNK_OVERLAP = 50    # Words shared between adjacent chunks


# ─────────────────────────────────────────
# CHUNKING
# ─────────────────────────────────────────

def chunk_text(text: str) -> list[str]:
    """
    Split a long text into overlapping chunks of ~500 words.
    Overlap ensures context isn't lost at chunk boundaries.
    """
    words  = text.split()
    chunks = []
    start  = 0

    while start < len(words):
        end   = start + CHUNK_SIZE
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start = end - CHUNK_OVERLAP  # Step back by overlap amount

    return chunks


# ─────────────────────────────────────────
# FILE READERS
# ─────────────────────────────────────────

def read_txt(file_path: str) -> str:
    """Read a plain text or markdown file."""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def read_pdf(file_path: str) -> str:
    """Extract text from a PDF file."""
    try:
        import pdfplumber
        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text
    except ImportError:
        raise ImportError("Run: pip install pdfplumber")


def read_file(file_path: str) -> str:
    """
    Read any supported file type and return raw text.
    Supported: .txt, .md, .pdf
    """
    ext = os.path.splitext(file_path)[1].lower()

    if ext in [".txt", ".md"]:
        return read_txt(file_path)
    elif ext == ".pdf":
        return read_pdf(file_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}. Supported: .txt .md .pdf")


# ─────────────────────────────────────────
# MAIN INGESTION FUNCTION
# ─────────────────────────────────────────

def ingest_file(file_path: str, vector_store: VectorStore) -> str:
    """
    Full ingestion pipeline for a single file:
    Read → Chunk → Embed → Store

    Returns a status message the agent can report back to the user.
    """
    if not os.path.exists(file_path):
        return f"Error: File not found at '{file_path}'"

    filename = os.path.basename(file_path)  # e.g. "my_notes.pdf"

    print(f"\n📄 Reading '{filename}'...")

    # Step 1 — Read the file
    try:
        text = read_file(file_path)
    except Exception as e:
        return f"Error reading file: {str(e)}"

    if not text.strip():
        return f"Error: File '{filename}' appears to be empty."

    word_count = len(text.split())
    print(f"   Read {word_count} words.")

    # Step 2 — Chunk the text
    chunks = chunk_text(text)
    print(f"   Split into {len(chunks)} chunks.")

    # Step 3 — Embed and store (handled by VectorStore)
    try:
        vector_store.add_chunks(chunks, filename)
    except Exception as e:
        return f"Error storing chunks: {str(e)}"

    return (
        f"✅ Successfully ingested '{filename}'. "
        f"{word_count} words split into {len(chunks)} chunks and stored."
    )


def ingest_url(url: str, vector_store: VectorStore) -> str:
    """
    Ingest a webpage by URL.
    Reuses the read_webpage tool logic, then chunks and stores it.
    """
    import requests
    from bs4 import BeautifulSoup

    print(f"\n🌐 Fetching '{url}'...")

    try:
        headers  = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()

        text  = soup.get_text(separator="\n")
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        text  = "\n".join(lines)

    except Exception as e:
        return f"Error fetching URL: {str(e)}"

    if not text.strip():
        return f"Error: No content found at '{url}'"

    word_count = len(text.split())
    chunks     = chunk_text(text)

    print(f"   Read {word_count} words, split into {len(chunks)} chunks.")

    try:
        vector_store.add_chunks(chunks, url)
    except Exception as e:
        return f"Error storing chunks: {str(e)}"

    return (
        f"✅ Successfully ingested URL '{url}'. "
        f"{word_count} words split into {len(chunks)} chunks and stored."
    )
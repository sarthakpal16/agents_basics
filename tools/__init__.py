# tools/__init__.py
#
# Assembles all tools into the two structures the agent needs:
#   TOOLS        — name -> callable, used to actually run a tool
#   TOOL_SCHEMAS — the JSON schemas Claude sees to decide when/how to call them

from tools.web import search_web, read_webpage
from tools.weather import get_weather
from tools.calculator import calculate
from tools.knowledge import ingest_document, search_documents, list_documents


# ─────────────────────────────────────────
# REGISTRY — maps names to functions
# ─────────────────────────────────────────

TOOLS = {
    "search_web": search_web,
    "calculate": calculate,
    "get_weather": get_weather,
    "read_webpage": read_webpage,
    "ingest_document":  ingest_document,
    "search_documents": search_documents,
    "list_documents":   list_documents,
}


# ─────────────────────────────────────────
# SCHEMAS — tells Claude what tools exist
# ─────────────────────────────────────────

TOOL_SCHEMAS = [
    {
        "name": "search_web",
        "description": "Search the web for current information on any topic. Use this when you need up to date facts, news, or general knowledge.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "The search query"}
            },
            "required": ["query"]
        }
    },
    {
        "name": "calculate",
        "description": "Evaluate a math expression. E.g. '(100 * 3.5) / 2'",
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {"type": "string", "description": "A math expression using +, -, *, /, ()"}
            },
            "required": ["expression"]
        }
    },
    {
        "name": "get_weather",
        "description": "Get the current weather for any city in the world.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "The city name e.g. 'Tokyo'"}
            },
            "required": ["city"]
        }
    },
    {
        "name": "read_webpage",
        "description": "Fetch and read the text content of any webpage given its URL. Use this to read articles, documentation, or any web page.",
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "The full URL of the webpage to read"}
            },
            "required": ["url"]
        }
    },
    {
        "name": "ingest_document",
        "description": (
            "Ingest a document into your personal knowledge base. "
            "Accepts a local file path (.txt, .md, .pdf) or a URL. "
            "Use this when the user wants to add or store a document."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "path_or_url": {
                    "type": "string",
                    "description": "A local file path like './notes.pdf' or a full URL"
                }
            },
            "required": ["path_or_url"]
        }
    },
    {
        "name": "search_documents",
        "description": (
            "Search your personal knowledge base for information. "
            "Use this when the user asks a question that might be answered "
            "by their stored documents, notes, or ingested URLs."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The question or topic to search for"
                }
            },
            "required": ["query"]
        }
    },
    {
        "name": "list_documents",
        "description": "List all documents currently stored in the knowledge base.",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    }
]

__all__ = ["TOOLS", "TOOL_SCHEMAS"]

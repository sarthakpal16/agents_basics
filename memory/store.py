# memory/store.py

import json
import os
from datetime import datetime

from config import MEMORY_FILE


def load_memory() -> list:
    """Load conversation history from file."""
    if not os.path.exists(MEMORY_FILE):
        return []

    try:
        with open(MEMORY_FILE, "r") as f:
            data = json.load(f)
            return data.get("messages", [])
    except Exception:
        return []


def save_memory(messages: list):
    """Save conversation history to file."""
    try:
        data = {
            "last_updated": datetime.now().isoformat(),
            "messages": messages
        }
        with open(MEMORY_FILE, "w") as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        print(f"Warning: Could not save memory: {e}")


def clear_memory():
    """Wipe the memory file — start fresh."""
    if os.path.exists(MEMORY_FILE):
        os.remove(MEMORY_FILE)
    print("🗑️  Memory cleared.")


def print_memory_summary(messages: list):
    """Print a readable summary of what's in memory."""
    if not messages:
        print("No memory yet.")
        return

    print(f"\n📚 Memory contains {len(messages)} messages:")
    for msg in messages:
        role = msg["role"].upper()
        # Content can be a string or a list (tool results)
        if isinstance(msg["content"], str):
            preview = msg["content"][:80]
        else:
            preview = f"[Tool interaction]"
        print(f"  {role}: {preview}...")
    print()

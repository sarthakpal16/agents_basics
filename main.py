# main.py

from agent import run_agent
from memory import load_memory, clear_memory, print_memory_summary

def chat():
    """Interactive chat loop with persistent memory."""

    messages = load_memory()

    if messages:
        print(f"💾 Loaded {len(messages)} messages from previous session.")
        print("   (Type 'memory' to see history, 'clear' to start fresh)\n")
    else:
        print("🤖 Second Brain Agent ready!\n")
        print("   Things you can try:")
        print("   - 'ingest this file: ./docs/notes.txt'")
        print("   - 'ingest this url: https://en.wikipedia.org/wiki/Retrieval-augmented_generation'")
        print("   - 'what documents do I have?'")
        print("   - 'what does my knowledge base say about X?'")
        print("   - 'search the web for X'")
        print("   - 'what is the weather in Seattle?'")
        print("   - 'calculate 1500 * 12'")

    print("\nCommands: 'quit' to exit | 'clear' to wipe memory | 'memory' to see history")
    print("-" * 60)

    while True:
        user_input = input("\nYou: ").strip()

        if not user_input:
            continue

        if user_input.lower() == "quit":
            print("Goodbye!")
            break

        if user_input.lower() == "clear":
            clear_memory()
            messages = []
            continue

        if user_input.lower() == "memory":
            print_memory_summary(messages)
            continue

        response, messages = run_agent(user_input, messages)


if __name__ == "__main__":
    chat()
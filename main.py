# main.py

from agent import run_agent
from memory import load_memory, clear_memory, print_memory_summary

def chat():
    """Interactive chat loop with persistent memory."""

    # Load any existing memory from previous sessions
    messages = load_memory()

    if messages:
        print(f"💾 Loaded {len(messages)} messages from previous session.")
        print("   (Type 'memory' to see history, 'clear' to start fresh)\n")
    else:
        print("🤖 Agent ready. Start chatting!\n")

    print("Commands: 'quit' to exit, 'clear' to wipe memory, 'memory' to see history\n")
    print("-" * 50)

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

        # Run the agent — pass in messages, get back updated messages
        response, messages = run_agent(user_input, messages)


if __name__ == "__main__":
    chat()
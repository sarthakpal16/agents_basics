# agent.py

import anthropic
import os
from dotenv import load_dotenv
from tools import TOOLS, TOOL_SCHEMAS
from memory import save_memory

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = """You are a helpful assistant with access to tools.
Think step by step. Use tools when you need real information.
Remember details the user shares — they may refer to them later.
Always give a clear final answer once you have what you need."""


def run_agent(user_message: str, messages: list) -> tuple[str, list]:
    """
    Run one turn of the agent.
    
    Takes the current message history and returns:
    - The agent's final response text
    - The updated message history
    """
    print(f"\n👤 User: {user_message}\n")

    # Add the new user message to history
    messages.append({"role": "user", "content": user_message})

    max_iterations = 10

    for iteration in range(max_iterations):
        print(f"🔄 Iteration {iteration + 1}")

        response = client.messages.create(
            model="claude-opus-4-5",
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            tools=TOOL_SCHEMAS,
            messages=messages
        )

        print(f"   Stop reason: {response.stop_reason}")

        # LLM is done — extract final answer
        if response.stop_reason == "end_turn":
            final_text = ""
            for block in response.content:
                if hasattr(block, "text"):
                    final_text = block.text

            # Save assistant response to history
            messages.append({
                "role": "assistant",
                "content": final_text
            })

            # Persist to file
            save_memory(messages)

            print(f"\n🤖 Agent: {final_text}\n")
            return final_text, messages

        # LLM wants to use a tool
        if response.stop_reason == "tool_use":
            messages.append({"role": "assistant", "content": response.content})

            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    tool_name = block.name
                    tool_input = block.input
                    tool_use_id = block.id

                    print(f"   🔧 Calling: {tool_name}({tool_input})")

                    try:
                        result = TOOLS[tool_name](**tool_input)
                    except Exception as e:
                        result = f"Tool error: {str(e)}"

                    print(f"   📦 Result: {result[:200]}...")  # Preview only

                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": tool_use_id,
                        "content": result
                    })

            messages.append({"role": "user", "content": tool_results})

    return "Agent hit max iterations.", messages
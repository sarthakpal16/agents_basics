
# tools.py

def get_weather(city: str) -> str:
    return f"It's 72°F and sunny in {city}."

def calculate(expression: str) -> str:
    try:
        result = eval(expression)
        return str(result)
    except Exception as e:
        return f"Error: {e}"

def search_web(query: str) -> str:
    return f"Top result for '{query}': Wikipedia article on {query}."

# Registry — maps tool names to functions
TOOLS = {
    "get_weather": get_weather,
    "calculate": calculate,
    "search_web": search_web,
}

# Schemas — tells the LLM what tools exist and how to call them
TOOL_SCHEMAS = [
    {
        "name": "get_weather",
        "description": "Get the current weather for a city.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "The city name"}
            },
            "required": ["city"]
        }
    },
    {
        "name": "calculate",
        "description": "Evaluate a math expression. E.g. '2 * (3 + 4)'",
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {"type": "string", "description": "A math expression"}
            },
            "required": ["expression"]
        }
    },
    {
        "name": "search_web",
        "description": "Search the web for information on a topic.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "The search query"}
            },
            "required": ["query"]
        }
    }
]
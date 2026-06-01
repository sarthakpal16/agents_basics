# tools.py

import os
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv()

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

# ─────────────────────────────────────────
# TOOL FUNCTIONS
# ─────────────────────────────────────────

def search_web(query: str) -> str:
    """Search the web using Tavily and return a clean summary."""
    try:
        response = tavily.search(query=query, max_results=3)
        results = response.get("results", [])

        if not results:
            return "No results found."

        # Format results cleanly for the agent
        formatted = []
        for r in results:
            formatted.append(f"Title: {r['title']}\nURL: {r['url']}\nSummary: {r['content']}\n")

        return "\n---\n".join(formatted)

    except Exception as e:
        return f"Search error: {str(e)}"


def calculate(expression: str) -> str:
    """Safely evaluate a math expression."""
    try:
        # Only allow safe math operations
        allowed = set("0123456789+-*/().,% ")
        if not all(c in allowed for c in expression):
            return "Error: Only basic math operations are allowed."
        result = eval(expression)
        return f"{expression} = {result}"
    except Exception as e:
        return f"Calculation error: {str(e)}"


def get_weather(city: str) -> str:
    """Get current weather for a city using Open-Meteo (free, no key needed)."""
    try:
        # First get coordinates for the city
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1"
        geo_response = requests.get(geo_url).json()

        if not geo_response.get("results"):
            return f"Could not find city: {city}"

        location = geo_response["results"][0]
        lat = location["latitude"]
        lon = location["longitude"]
        name = location["name"]
        country = location.get("country", "")

        # Now get the weather
        weather_url = (
            f"https://api.open-meteo.com/v1/forecast"
            f"?latitude={lat}&longitude={lon}"
            f"&current=temperature_2m,weather_code,wind_speed_10m"
            f"&temperature_unit=fahrenheit"
        )
        weather = requests.get(weather_url).json()
        current = weather["current"]

        temp = current["temperature_2m"]
        wind = current["wind_speed_10m"]

        return f"Weather in {name}, {country}: {temp}°F, wind speed {wind} mph."

    except Exception as e:
        return f"Weather error: {str(e)}"


def read_webpage(url: str) -> str:
    """Fetch and extract the main text content from a webpage."""
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # Remove noise
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()

        text = soup.get_text(separator="\n")

        # Clean up whitespace
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        clean_text = "\n".join(lines)

        # Cap at 3000 characters so we don't overflow context
        if len(clean_text) > 3000:
            clean_text = clean_text[:3000] + "\n\n[Content truncated...]"

        return clean_text

    except Exception as e:
        return f"Webpage error: {str(e)}"


# ─────────────────────────────────────────
# REGISTRY — maps names to functions
# ─────────────────────────────────────────

TOOLS = {
    "search_web": search_web,
    "calculate": calculate,
    "get_weather": get_weather,
    "read_webpage": read_webpage,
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
    }
]
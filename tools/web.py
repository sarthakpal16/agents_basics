# tools/web.py

import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient

from config import TAVILY_API_KEY

tavily = TavilyClient(api_key=TAVILY_API_KEY)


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

"""
POC 3: MCP Server for LangGraph Integration
Exposes tools that a ReAct agent will use via MCP.
"""
import html
from mcp.server.fastmcp import FastMCP
from logger import get_logger

log = get_logger("poc3.server")
mcp = FastMCP("langgraph-tools-server")


@mcp.tool()
def add(a: float, b: float) -> float:
    """Add two numbers."""
    log.debug("add called: a=%s, b=%s", a, b)
    result = a + b
    log.debug("add result: %s", result)
    return result


@mcp.tool()
def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    log.debug("multiply called: a=%s, b=%s", a, b)
    result = a * b
    log.debug("multiply result: %s", result)
    return result


@mcp.tool()
def get_weather(city: str) -> str:
    """Get the current weather for a city (mock data)."""
    log.debug("get_weather called: city=%s", city)
    mock_weather = {
        "london": "Cloudy, 15°C",
        "new york": "Sunny, 22°C",
        "tokyo": "Rainy, 18°C",
    }
    safe_city = html.escape(city)
    result = mock_weather.get(city.lower())
    if result is None:
        log.warning("No weather data for city: %s", safe_city)
        return f"Weather data not available for {safe_city}"
    log.debug("get_weather result for %s: %s", safe_city, result)
    return result


@mcp.tool()
def search_knowledge_base(query: str) -> str:
    """Search the internal knowledge base for information."""
    log.debug("search_knowledge_base called: query=%s", query)
    kb = {
        "mcp": "Model Context Protocol is an open standard for connecting AI models to tools.",
        "vertexai": "Vertex AI is Google Cloud's unified ML platform.",
        "langgraph": "LangGraph is a library for building stateful multi-actor LLM applications.",
    }
    for key, value in kb.items():
        if key in query.lower():
            log.debug("Knowledge base hit for key: %s", key)
            return value
    log.warning("No knowledge base match for query: %s", query)
    return "No relevant information found in knowledge base."


if __name__ == "__main__":
    log.info("Starting LangGraph MCP server (stdio transport)")
    mcp.run()

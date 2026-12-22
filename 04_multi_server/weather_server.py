"""
POC 4: Multi-Server Setup — Weather Server
"""
import html
from mcp.server.fastmcp import FastMCP
from logger import get_logger

log = get_logger("poc4.weather_server")
mcp = FastMCP("weather-server")

MOCK_WEATHER_DB = {
    "london":   {"temp": "15°C", "condition": "Cloudy",   "humidity": "80%"},
    "new york": {"temp": "22°C", "condition": "Sunny",    "humidity": "55%"},
    "tokyo":    {"temp": "18°C", "condition": "Rainy",    "humidity": "90%"},
    "sydney":   {"temp": "25°C", "condition": "Clear",    "humidity": "60%"},
    "paris":    {"temp": "12°C", "condition": "Overcast", "humidity": "75%"},
}


@mcp.tool()
def get_weather(city: str) -> str:
    """Get current weather for a city."""
    log.debug("get_weather called: city=%s", city)
    data = MOCK_WEATHER_DB.get(city.lower())
    if not data:
        log.warning("No weather data found for city: %s", city)
        return f"Weather data not available for '{html.escape(city)}'."
    result = f"{html.escape(city.title())}: {data['condition']}, {data['temp']}, Humidity: {data['humidity']}"
    log.debug("get_weather result: %s", result)
    return result


@mcp.tool()
def list_available_cities() -> list[str]:
    """List all cities with available weather data."""
    log.debug("list_available_cities called")
    cities = list(MOCK_WEATHER_DB.keys())
    log.debug("Available cities: %s", cities)
    return cities


if __name__ == "__main__":
    log.info("Starting weather MCP server (stdio transport)")
    mcp.run()

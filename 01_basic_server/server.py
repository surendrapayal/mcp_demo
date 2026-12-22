"""
POC 1: Basic MCP Server
Exposes simple tools via stdio transport.
"""
import html
from mcp.server.fastmcp import FastMCP
from logger import get_logger

log = get_logger("poc1.server")
mcp = FastMCP("basic-demo-server")


@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers."""
    log.debug("add called: a=%s, b=%s", a, b)
    result = a + b
    log.debug("add result: %s", result)
    return result


@mcp.tool()
def greet(name: str) -> str:
    """Greet a person by name."""
    log.debug("greet called: name=%s", name)
    return f"Hello, {html.escape(name)}! Welcome to MCP."


@mcp.resource("info://server")
def server_info() -> str:
    """Returns basic server info."""
    log.debug("server_info resource requested")
    return "Basic MCP Demo Server v1.0"


if __name__ == "__main__":
    log.info("Starting basic MCP server (stdio transport)")
    mcp.run()

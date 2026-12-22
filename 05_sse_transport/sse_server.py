"""
POC 5: SSE Transport — MCP Server over HTTP
Run this server, then connect via the SSE client.

Start server:
    uv run python sse_server.py

Server will be available at: http://<SSE_HOST>:<SSE_PORT>/sse
"""
import html
import os
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from logger import get_logger

load_dotenv(dotenv_path=Path(__file__).parent.parent / ".env", override=True)
log = get_logger("poc5.sse_server")

SSE_HOST = os.getenv("SSE_HOST", "127.0.0.1")
SSE_PORT = int(os.getenv("SSE_PORT", "8000"))

mcp = FastMCP("sse-demo-server")


@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers."""
    log.debug("add called: a=%s, b=%s", a, b)
    result = a + b
    log.debug("add result: %s", result)
    return result


@mcp.tool()
def echo(message: str) -> str:
    """Echo back the message with a timestamp."""
    log.debug("echo called: message=%s", message)
    result = f"[{datetime.now().strftime('%H:%M:%S')}] Echo: {html.escape(message)}"
    log.debug("echo result: %s", result)
    return result


@mcp.resource("info://sse-server")
def server_info() -> str:
    """Returns SSE server info."""
    log.debug("server_info resource requested")
    return "SSE MCP Demo Server — running over HTTP transport."


if __name__ == "__main__":
    log.info("Starting SSE MCP server on http://%s:%s/sse", SSE_HOST, SSE_PORT)
    mcp.run(transport="sse", host=SSE_HOST, port=SSE_PORT)

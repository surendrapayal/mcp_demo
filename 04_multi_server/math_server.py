"""
POC 4: Multi-Server Setup — Math Server
"""
from mcp.server.fastmcp import FastMCP
from logger import get_logger

log = get_logger("poc4.math_server")
mcp = FastMCP("math-server")


@mcp.tool()
def add(a: float, b: float) -> float:
    """Add two numbers."""
    log.debug("add called: a=%s, b=%s", a, b)
    result = a + b
    log.debug("add result: %s", result)
    return result


@mcp.tool()
def subtract(a: float, b: float) -> float:
    """Subtract b from a."""
    log.debug("subtract called: a=%s, b=%s", a, b)
    result = a - b
    log.debug("subtract result: %s", result)
    return result


@mcp.tool()
def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    log.debug("multiply called: a=%s, b=%s", a, b)
    result = a * b
    log.debug("multiply result: %s", result)
    return result


@mcp.tool()
def divide(a: float, b: float) -> float:
    """Divide a by b."""
    log.debug("divide called: a=%s, b=%s", a, b)
    if b == 0:
        log.warning("Division by zero attempted: a=%s, b=%s", a, b)
        raise ValueError("Cannot divide by zero.")
    result = a / b
    log.debug("divide result: %s", result)
    return result


if __name__ == "__main__":
    log.info("Starting math MCP server (stdio transport)")
    mcp.run()

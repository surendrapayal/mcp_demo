"""
POC 5: SSE Transport — MCP Client over HTTP
Connects to the SSE server running at localhost:8000.

Make sure sse_server.py is running before executing this client:
    uv run python sse_server.py
"""
import asyncio
import os

from pathlib import Path

from dotenv import load_dotenv
from mcp.client.sse import sse_client
from mcp import ClientSession
from logger import get_logger

load_dotenv(dotenv_path=Path(__file__).parent.parent / ".env", override=True)
log = get_logger("poc5.sse_client")

SSE_HOST = os.getenv("SSE_HOST", "127.0.0.1")
SSE_PORT = int(os.getenv("SSE_PORT", "8000"))


async def main():
    server_url = f"http://{SSE_HOST}:{SSE_PORT}/sse"
    log.info("Connecting to SSE server at %s", server_url)

    async with sse_client(server_url) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            log.debug("SSE MCP session initialized")

            tools_response = await session.list_tools()
            if not tools_response.tools:
                log.warning("No tools returned by SSE server")
            else:
                log.info("Available tools:")
                for tool in tools_response.tools:
                    log.info("  - %s: %s", tool.name, tool.description)

            try:
                result = await session.call_tool("add", {"a": 100, "b": 200})
                log.info("Tool 'add' (100 + 200) => %s", result.content[0].text)
            except Exception:
                log.exception("Failed to call tool 'add'")

            try:
                result = await session.call_tool("echo", {"message": "Hello from SSE client!"})
                log.info("Tool 'echo' => %s", result.content[0].text)
            except Exception:
                log.exception("Failed to call tool 'echo'")


if __name__ == "__main__":
    asyncio.run(main())

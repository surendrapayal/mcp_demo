"""
POC 2: Basic MCP Client
Connects to the basic server via stdio and lists/calls tools.
"""
import asyncio
from pathlib import Path

from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from logger import get_logger

load_dotenv(dotenv_path=Path(__file__).parent.parent / ".env", override=True)
log = get_logger("poc2.client")


async def main():
    server_params = StdioServerParameters(
        command="uv",
        args=["run", "python", "../01_basic_server/server.py"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            log.debug("MCP session initialized")

            tools_response = await session.list_tools()
            if not tools_response.tools:
                log.warning("No tools returned by server")
            else:
                log.info("Available tools:")
                for tool in tools_response.tools:
                    log.info("  - %s: %s", tool.name, tool.description)

            resources_response = await session.list_resources()
            if not resources_response.resources:
                log.warning("No resources returned by server")
            else:
                log.info("Available resources:")
                for resource in resources_response.resources:
                    log.info("  - %s: %s", resource.uri, resource.description)

            try:
                result = await session.call_tool("add", {"a": 3, "b": 7})
                log.info("Tool 'add' (3 + 7) => %s", result.content[0].text)
            except Exception:
                log.exception("Failed to call tool 'add'")

            try:
                result = await session.call_tool("greet", {"name": "MCP Learner"})
                log.info("Tool 'greet' => %s", result.content[0].text)
            except Exception:
                log.exception("Failed to call tool 'greet'")

            try:
                resource_result = await session.read_resource("info://server")
                log.info("Resource 'info://server' => %s", resource_result.contents[0].text)
            except Exception:
                log.exception("Failed to read resource 'info://server'")


if __name__ == "__main__":
    asyncio.run(main())

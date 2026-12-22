"""
POC 4: Multi-Server MCP Agent with Vertex AI
Connects to math-server and weather-server simultaneously using MultiServerMCPClient.

Prerequisites:
    gcloud auth application-default login
    gcloud config set project YOUR_PROJECT_ID
"""
import asyncio
import os

from dotenv import load_dotenv
from langchain_google_vertexai import ChatVertexAI
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from logger import get_logger

load_dotenv()
log = get_logger("poc4.multi_agent")

# -- Vertex AI --------------------------------------------------
PROJECT_ID = os.getenv("GCP_PROJECT_ID")
LOCATION   = os.getenv("GCP_LOCATION", "us-central1")

# -- LLM --------------------------------------------------------
MODEL                   = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
LLM_TEMPERATURE         = float(os.getenv("LLM_TEMPERATURE", "0"))
LLM_MAX_TOKENS          = int(os.getenv("LLM_MAX_TOKENS", "2048"))
LLM_TOP_P               = float(os.getenv("LLM_TOP_P", "0.95"))
LLM_TOP_K               = int(os.getenv("LLM_TOP_K", "40"))
LLM_MAX_RETRIES         = int(os.getenv("LLM_MAX_RETRIES", "6"))
LLM_REQUEST_PARALLELISM = int(os.getenv("LLM_REQUEST_PARALLELISM", "5"))
LLM_TIMEOUT             = float(os.getenv("LLM_TIMEOUT", "60"))
LLM_STREAMING           = os.getenv("LLM_STREAMING", "false").lower() == "true"

# -- Agent ------------------------------------------------------
AGENT_MAX_ITERATIONS = int(os.getenv("AGENT_MAX_ITERATIONS", "10"))
AGENT_DEBUG          = os.getenv("AGENT_DEBUG", "false").lower() == "true"
AGENT_SYSTEM_PROMPT  = os.getenv("AGENT_SYSTEM_PROMPT", "You are a helpful assistant.")


def _validate_config() -> None:
    if not PROJECT_ID or PROJECT_ID == "your-gcp-project-id":
        raise ValueError("GCP_PROJECT_ID is not set. Update it in your .env file.")


async def main():
    _validate_config()
    log.debug(
        "LLM config: model=%s, project=%s, location=%s, temperature=%s, max_tokens=%s, "
        "top_p=%s, top_k=%s, max_retries=%s, parallelism=%s, timeout=%s, streaming=%s",
        MODEL, PROJECT_ID, LOCATION, LLM_TEMPERATURE, LLM_MAX_TOKENS,
        LLM_TOP_P, LLM_TOP_K, LLM_MAX_RETRIES, LLM_REQUEST_PARALLELISM, LLM_TIMEOUT, LLM_STREAMING,
    )

    llm = ChatVertexAI(
        model=MODEL,
        project=PROJECT_ID,
        location=LOCATION,
        temperature=LLM_TEMPERATURE,
        max_tokens=LLM_MAX_TOKENS,
        top_p=LLM_TOP_P,
        top_k=LLM_TOP_K,
        max_retries=LLM_MAX_RETRIES,
        request_parallelism=LLM_REQUEST_PARALLELISM,
        timeout=LLM_TIMEOUT,
        streaming=LLM_STREAMING,
    )

    async with MultiServerMCPClient(
        {
            "math": {
                "command": "uv",
                "args": ["run", "python", "math_server.py"],
                "transport": "stdio",
            },
            "weather": {
                "command": "uv",
                "args": ["run", "python", "weather_server.py"],
                "transport": "stdio",
            },
        }
    ) as client:
        tools = client.get_tools()
        if not tools:
            log.warning("No tools loaded from any server — agent will have no tools")
        else:
            log.info("Loaded %d tools from all servers: %s", len(tools), [t.name for t in tools])

        agent = create_react_agent(
            llm,
            tools,
            prompt=AGENT_SYSTEM_PROMPT,
            debug=AGENT_DEBUG,
        )

        queries = [
            "What is (15 + 25) multiplied by 3?",
            "What is the weather in Tokyo and Paris?",
            "Add the temperatures: London is 15 and New York is 22. What is the sum?",
        ]

        for query in queries:
            log.info("Query: %s", query)
            try:
                response = await agent.ainvoke(
                    {"messages": [("human", query)]},
                    {"recursion_limit": AGENT_MAX_ITERATIONS},
                )
                log.info("Answer: %s", response["messages"][-1].content)
            except Exception:
                log.exception("Agent failed for query: %s", query)


if __name__ == "__main__":
    asyncio.run(main())

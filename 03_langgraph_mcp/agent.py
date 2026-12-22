"""
POC 3: LangGraph ReAct Agent with MCP Tools + Vertex AI
Uses Application Default Credentials (ADC) for Vertex AI authentication.

Prerequisites:
    gcloud auth application-default login
    gcloud config set project YOUR_PROJECT_ID
"""
import asyncio
import os

from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_mcp_adapters.tools import load_mcp_tools
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from logger import get_logger

load_dotenv(dotenv_path=Path(__file__).parent.parent / ".env", override=True)
log = get_logger("poc3.agent")

# -- Vertex AI (ADC) --------------------------------------------
PROJECT_ID = os.getenv("GCP_PROJECT_ID")
LOCATION   = os.getenv("GCP_LOCATION", "us-central1")

# -- LLM --------------------------------------------------------
MODEL               = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
LLM_TEMPERATURE     = float(os.getenv("LLM_TEMPERATURE", "0"))
LLM_MAX_TOKENS      = int(os.getenv("LLM_MAX_TOKENS", "2048"))
LLM_TOP_P           = float(os.getenv("LLM_TOP_P", "0.95"))
LLM_TOP_K           = int(os.getenv("LLM_TOP_K", "40"))
LLM_RETRIES         = int(os.getenv("LLM_RETRIES", "6"))
LLM_REQUEST_TIMEOUT = float(os.getenv("LLM_REQUEST_TIMEOUT", "60"))
LLM_STREAMING       = os.getenv("LLM_STREAMING", "false").lower() == "true"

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
        "top_p=%s, top_k=%s, retries=%s, timeout=%s, streaming=%s",
        MODEL, PROJECT_ID, LOCATION, LLM_TEMPERATURE, LLM_MAX_TOKENS,
        LLM_TOP_P, LLM_TOP_K, LLM_RETRIES, LLM_REQUEST_TIMEOUT, LLM_STREAMING,
    )

    # Models with fixed sampling defaults (e.g. gemini-2.5-flash-lite) ignore
    # temperature/top_p/top_k — only pass them when explicitly enabled.
    sampling_params = {}
    if os.getenv("LLM_TEMPERATURE") is not None:
        sampling_params = {
            "temperature": LLM_TEMPERATURE,
            "top_p": LLM_TOP_P,
            "top_k": LLM_TOP_K,
        }

    llm = ChatGoogleGenerativeAI(
        model=MODEL,
        vertexai=True,
        project=PROJECT_ID,
        location=LOCATION,
        max_tokens=LLM_MAX_TOKENS,
        retries=LLM_RETRIES,
        request_timeout=LLM_REQUEST_TIMEOUT,
        streaming=LLM_STREAMING,
        **sampling_params,
    )

    server_params = StdioServerParameters(
        command="uv",
        args=["run", "python", "server.py"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            log.debug("MCP session initialized")

            tools = await load_mcp_tools(session)
            if not tools:
                log.warning("No MCP tools loaded from server — agent will have no tools")
            else:
                log.info("Loaded %d MCP tools: %s", len(tools), [t.name for t in tools])

            agent = create_agent(
                llm,
                tools,
                system_prompt=AGENT_SYSTEM_PROMPT,
                debug=AGENT_DEBUG,
            )

            queries = [
                "What is 25 multiplied by 4, then add 10 to the result?",
                "What is the weather in London and Tokyo?",
                "Tell me about MCP and LangGraph.",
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

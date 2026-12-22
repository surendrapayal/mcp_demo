# MCP Demo — Model Context Protocol POC

A hands-on learning repository for **Model Context Protocol (MCP)** using:
- **Vertex AI (Gemini)** with Application Default Credentials (ADC)
- **LangGraph** for ReAct agents
- **uv** for package management
- **Python MCP SDK** (`mcp`, `FastMCP`)

---

## What is MCP?

Model Context Protocol is an open standard that lets AI models connect to external tools,
data sources, and services in a standardized way — like a "USB-C port" for AI integrations.

```
LLM App ──MCP──> Math Server
LLM App ──MCP──> Weather Server
LLM App ──MCP──> Database Server
```

See the full learning guide: [docs/mcp_learning_guide.md](docs/mcp_learning_guide.md)

---

## Prerequisites

### 1. Python & uv
```bash
# Install uv (if not already installed)
pip install uv

# Install all dependencies
uv sync
```

### 2. Vertex AI — Application Default Credentials (ADC)
No API keys needed. Authenticate using your Google Cloud account:

```bash
# Install gcloud CLI: https://cloud.google.com/sdk/docs/install

# Login with ADC
gcloud auth application-default login

# Set your project
gcloud config set project YOUR_PROJECT_ID
```

### 3. Update Project ID
In `03_langgraph_mcp/agent.py` and `04_multi_server/multi_agent.py`, update:
```python
PROJECT_ID = "your-gcp-project-id"   # <-- replace this
LOCATION   = "us-central1"            # <-- replace if needed
```

---

## Project Structure

```
mcp_demo/
│
├── 01_basic_server/
│   └── server.py              # Basic MCP server with tools + resource (stdio)
│
├── 02_basic_client/
│   └── client.py              # MCP client — list and call tools
│
├── 03_langgraph_mcp/
│   ├── server.py              # MCP server with richer tools
│   └── agent.py               # LangGraph ReAct agent using MCP tools + Vertex AI
│
├── 04_multi_server/
│   ├── math_server.py         # MCP server — math tools
│   ├── weather_server.py      # MCP server — weather tools
│   └── multi_agent.py         # Agent connecting to both servers simultaneously
│
├── 05_sse_transport/
│   ├── sse_server.py          # MCP server over HTTP (SSE transport)
│   └── sse_client.py          # MCP client connecting via HTTP
│
├── docs/
│   └── mcp_learning_guide.md  # Full learning guide with docs & reading order
│
├── pyproject.toml             # uv project config + dependencies
└── README.md
```

---

## Running the POCs

Run the POCs **in order** — each one builds on the previous.
See [docs/mcp_learning_guide.md](docs/mcp_learning_guide.md) for the full POC progression table.

---

### POC 1 — Basic MCP Server *(start here)*
> **Concepts:** Tools, Resources, stdio transport, FastMCP
> **Learn first:** MCP Introduction → Architecture → MCP Tools

```bash
cd 01_basic_server
uv run python server.py
```
Verifies the server starts and exposes tools over stdio. No client yet — just confirm it runs without errors.

---

### POC 2 — Basic MCP Client *(second)*
> **Concepts:** ClientSession, `tools/list`, `tools/call`, JSON-RPC message flow
> **Learn first:** JSON-RPC 2.0 spec → MCP Client concept

```bash
cd 02_basic_client
uv run python client.py
```
Connects to the POC 1 server, lists available tools, and calls them. Shows the full MCP request/response cycle.

---

### POC 3 — LangGraph + MCP + Vertex AI *(third)*
> **Concepts:** `load_mcp_tools`, `create_react_agent`, ReAct loop, Vertex AI (ADC)
> **Learn first:** MCP Python SDK → `langchain-mcp-adapters` README → LangGraph ReAct agent docs

```bash
cd 03_langgraph_mcp
uv run python agent.py
```
Wires MCP tools into a LangGraph ReAct agent backed by Gemini on Vertex AI. The agent autonomously decides which tools to call.

---

### POC 4 — Multi-Server Agent *(fourth)*
> **Concepts:** `MultiServerMCPClient`, connecting to multiple MCP servers simultaneously
> **Learn first:** MCP Clients concept → MultiServerMCPClient example

```bash
cd 04_multi_server
uv run python multi_agent.py
```
One agent connects to both `math_server.py` and `weather_server.py` at the same time, routing tool calls to the correct server.

---

### POC 5 — SSE Transport *(fifth)*
> **Concepts:** HTTP/SSE transport, remote MCP server, client connecting over HTTP
> **Learn first:** MCP Transports overview → SSE transport spec → MDN SSE explainer

```bash
# Terminal 1 — start the server
cd 05_sse_transport
uv run python sse_server.py

# Terminal 2 — run the client
cd 05_sse_transport
uv run python sse_client.py
```
Runs the MCP server as an HTTP process instead of a subprocess. The client connects over HTTP rather than stdio — simulating a real remote deployment.

---

## Dependencies

| Package | Purpose |
|---------|---------|
| `mcp` | MCP Python SDK — server & client |
| `langchain-mcp-adapters` | Load MCP tools into LangChain/LangGraph |
| `langgraph` | ReAct agent framework |
| `langchain` | `create_agent` — ReAct agent factory |
| `langchain-google-genai` | Vertex AI / Gemini LLM integration (via `vertexai=True`) |
| `google-auth` | ADC authentication support |

---

## Learning Path

Follow the structured learning guide in [docs/mcp_learning_guide.md](docs/mcp_learning_guide.md):

1. Foundation — MCP intro, JSON-RPC 2.0, Architecture
2. Core Concepts — Tools, Resources, Prompts
3. Transport — stdio vs SSE
4. Python SDK — `mcp`, `FastMCP`
5. LangGraph Integration — `langchain-mcp-adapters`
6. Multi-Server — `MultiServerMCPClient`

---

## Useful Links

- MCP Official Docs: https://modelcontextprotocol.io
- MCP Specification: https://spec.modelcontextprotocol.io
- MCP Python SDK: https://github.com/modelcontextprotocol/python-sdk
- langchain-mcp-adapters: https://github.com/langchain-ai/langchain-mcp-adapters
- Official MCP Servers: https://github.com/modelcontextprotocol/servers
- Vertex AI Docs: https://cloud.google.com/vertex-ai/docs
- ADC Setup: https://cloud.google.com/docs/authentication/application-default-credentials

# MCP Learning Guide

Complete learning roadmap for Model Context Protocol (MCP) — from concepts to hands-on implementation.

---

## Why MCP Exists

Before MCP, every AI app had to build custom integrations for every tool or data source.
MCP standardizes this with a single protocol:

```
Without MCP:  LLM App ──custom code──> GitHub
              LLM App ──custom code──> Database
              LLM App ──custom code──> Filesystem

With MCP:     LLM App ──MCP──> GitHub MCP Server
              LLM App ──MCP──> Database MCP Server
              LLM App ──MCP──> Filesystem MCP Server
```

---

## Core Architecture

```
┌─────────────────────────────────────────┐
│              MCP HOST                   │
│  (Claude Desktop / Your Python App)     │
│                                         │
│   ┌──────────┐    ┌──────────────────┐  │
│   │MCP Client│◄──►│   LLM (Gemini /  │  │
│   │          │    │   Claude / GPT)  │  │
│   └────┬─────┘    └──────────────────┘  │
└────────┼────────────────────────────────┘
         │ MCP Protocol (JSON-RPC 2.0)
    ┌────▼─────┐    ┌──────────┐
    │MCP Server│    │MCP Server│
    │(tools,   │    │(tools,   │
    │resources)│    │resources)│
    └──────────┘    └──────────┘
```

**3 key players:**
- **Host** — the app that runs everything (e.g., Claude Desktop, your Python script)
- **Client** — lives inside the host, manages connection to ONE server
- **Server** — exposes capabilities (tools, resources, prompts)

---

## MCP Client vs MCP Server

| Aspect | MCP Client | MCP Server |
|--------|-----------|------------|
| Role | Consumes capabilities | Exposes capabilities |
| Who builds it | You (the AI app developer) | You or third parties |
| Lives in | Host application | Separate process |
| Initiates connection | Yes | No, waits for client |
| Knows about LLM | Yes | No — LLM-agnostic |
| Example | Your LangGraph agent | GitHub / Filesystem server |
| Analogy | REST API consumer | REST API provider |

---

## Server Primitives (What a Server Can Expose)

| Primitive | What it is | LangChain Equivalent | Controlled by |
|-----------|-----------|----------------------|---------------|
| **Tools** | Functions LLM can call | LangChain Tools | LLM decides when to call |
| **Resources** | Data/files LLM can read | Document loaders | Client/app decides |
| **Prompts** | Reusable prompt templates | PromptTemplate | User decides |

---

## Transport Layer

| Transport | Use Case | How it works |
|-----------|----------|-------------|
| **stdio** | Local servers | Client spawns server as subprocess via stdin/stdout |
| **SSE (HTTP)** | Remote servers | Server runs as HTTP server, client connects via HTTP |

---

## MCP Message Flow

```
1. Client connects to Server
2. Client sends "initialize"  → Server responds with capabilities
3. Client sends "tools/list"  → Server returns available tools
4. LLM decides to call a tool
5. Client sends "tools/call"  → Server executes & returns result
6. Result goes back to LLM
7. LLM generates final response
```

---

## MCP vs LangChain Concepts

| Concept you know | MCP Equivalent |
|-----------------|----------------|
| LangChain Tool | MCP Tool |
| Tool executor in LangGraph | MCP Client |
| Custom tool server | MCP Server |
| Tool schema (args, description) | MCP Tool schema (JSON Schema) |
| Agent deciding to call a tool | LLM + MCP Client together |

---

## Common Misconceptions

- MCP server is **NOT** an LLM — it has no AI, just functions
- MCP client is **NOT** the same as MCP host — client is a component inside the host
- MCP does **NOT** replace LangChain/LangGraph — it complements them
- One MCP client connects to **ONE** server — for multiple servers, use multiple clients or `MultiServerMCPClient`

---

## Topics to Study (in order)

### 1. JSON-RPC 2.0
MCP uses JSON-RPC 2.0 as its message format for all client-server communication.

- Official spec: https://www.jsonrpc.org/specification
- Key things to understand:
  - Request/Response structure (`id`, `method`, `params`, `result`)
  - Notification (request with no response)
  - Error handling format

---

### 2. MCP Specification
The official protocol specification — the source of truth.

- Main spec: https://spec.modelcontextprotocol.io
- Architecture: https://spec.modelcontextprotocol.io/specification/architecture/
- Server features: https://spec.modelcontextprotocol.io/specification/server/
- Client features: https://spec.modelcontextprotocol.io/specification/client/
- Transports: https://spec.modelcontextprotocol.io/specification/basic/transports/

---

### 3. stdio vs SSE Transport
- MCP Transports concept page: https://modelcontextprotocol.io/docs/concepts/transports
- stdio deep dive: https://spec.modelcontextprotocol.io/specification/basic/transports/#stdio
- SSE deep dive: https://spec.modelcontextprotocol.io/specification/basic/transports/#http-with-sse
- MDN SSE explainer: https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events

---

### 4. Tool Schema (JSON Schema)
MCP tools use JSON Schema to describe their inputs.

- MCP Tools concept: https://modelcontextprotocol.io/docs/concepts/tools
- JSON Schema getting started: https://json-schema.org/learn/getting-started-step-by-step
- JSON Schema reference: https://json-schema.org/understanding-json-schema/
- Key things to understand:
  - `type`, `properties`, `required` fields
  - How MCP uses `inputSchema` to describe tool arguments

---

### 5. MCP Python SDK (`mcp` library + `FastMCP`)
- GitHub repo + README: https://github.com/modelcontextprotocol/python-sdk
- FastMCP quickstart: https://github.com/modelcontextprotocol/python-sdk?tab=readme-ov-file#quick-start
- PyPI page: https://pypi.org/project/mcp/
- Official Python examples: https://github.com/modelcontextprotocol/python-sdk/tree/main/examples

---

### 6. MCP + LangGraph (`langchain-mcp-adapters`)
- GitHub repo: https://github.com/langchain-ai/langchain-mcp-adapters
- PyPI page: https://pypi.org/project/langchain-mcp-adapters/
- LangGraph docs: https://langchain-ai.github.io/langgraph/
- LangGraph ReAct agent: https://langchain-ai.github.io/langgraph/reference/prebuilt/#langgraph.prebuilt.chat_agent_executor.create_react_agent
- LangChain tools concept: https://python.langchain.com/docs/concepts/tools/

---

### 7. Multi-Server Setups
- MCP Clients concept: https://modelcontextprotocol.io/docs/concepts/clients
- MultiServerMCPClient example: https://github.com/langchain-ai/langchain-mcp-adapters?tab=readme-ov-file#multi-server-example
- Official MCP servers repo: https://github.com/modelcontextprotocol/servers

---

## Suggested Reading Order

```
Phase 1: Foundation (Day 1)
├── 1. MCP Introduction
│      https://modelcontextprotocol.io/introduction
│
├── 2. JSON-RPC 2.0 Spec (skim — focus on request/response structure)
│      https://www.jsonrpc.org/specification
│
└── 3. MCP Architecture
       https://modelcontextprotocol.io/docs/concepts/architecture
       https://spec.modelcontextprotocol.io/specification/architecture/

Phase 2: Core Concepts (Day 2)
├── 4. MCP Tools
│      https://modelcontextprotocol.io/docs/concepts/tools
│      https://json-schema.org/learn/getting-started-step-by-step
│
├── 5. MCP Resources
│      https://modelcontextprotocol.io/docs/concepts/resources
│
└── 6. MCP Prompts
       https://modelcontextprotocol.io/docs/concepts/prompts

Phase 3: Transport (Day 2-3)
├── 7. MCP Transports overview
│      https://modelcontextprotocol.io/docs/concepts/transports
│
├── 8. stdio transport
│      https://spec.modelcontextprotocol.io/specification/basic/transports/#stdio
│
└── 9. SSE transport
       https://spec.modelcontextprotocol.io/specification/basic/transports/#http-with-sse
       https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events

Phase 4: Python SDK (Day 3)
├── 10. MCP Python SDK README
│       https://github.com/modelcontextprotocol/python-sdk
│
└── 11. SDK Examples
        https://github.com/modelcontextprotocol/python-sdk/tree/main/examples

Phase 5: LangGraph Integration (Day 4)
├── 12. langchain-mcp-adapters README
│       https://github.com/langchain-ai/langchain-mcp-adapters
│
└── 13. LangGraph ReAct agent docs
        https://langchain-ai.github.io/langgraph/reference/prebuilt/

Phase 6: Multi-Server & Real World (Day 4-5)
├── 14. Multi-server MCP client
│       https://github.com/langchain-ai/langchain-mcp-adapters#multi-server-example
│
├── 15. Official MCP servers (browse for inspiration)
│       https://github.com/modelcontextprotocol/servers
│
└── 16. Full MCP Specification (reference)
        https://spec.modelcontextprotocol.io
```

---

## POC Progression

| # | POC | Concepts Covered | Folder |
|---|-----|-----------------|--------|
| 1 | Basic MCP Server | Tools, Resources, stdio | `01_basic_server/` |
| 2 | Basic MCP Client | ClientSession, list/call tools | `02_basic_client/` |
| 3 | LangGraph + MCP | MCP + ReAct agent + Vertex AI | `03_langgraph_mcp/` |
| 4 | Multi-Server Agent | MultiServerMCPClient | `04_multi_server/` |
| 5 | SSE Transport | HTTP transport, remote server | `05_sse_transport/` |

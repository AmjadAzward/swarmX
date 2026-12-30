# SwarmX delivery status

Local development release. The full specification remains in progress.

| Area | Status | Evidence or remaining work |
|---|---|---|
| FastAPI, SQLite and LangGraph | Tested | Loopback startup on macOS ARM64. Python 3.12. Nineteen pytest cases passed. |
| Next.js and React Flow | Tested | Production build and strict type checking passed. Four Chromium tests passed. The first installed Document pulse, ran it, approved the report, checked download availability and opened replay. The second covered file input, fresh approvals, run comparison, ZIP download and filters. Additional checks covered saved dashboard selection, approval navigation, connection testing and tab isolation. Visual graph editing needs browser coverage. |
| Agent and team creation | Tested | Local text operations in sequential, parallel, hierarchical, consensus, debate and dynamic graphs. These tests exercise routing, not model judgment. |
| Approval inbox | Tested | Deadline ordering, pagination, workspace isolation and approval resolution after 1,010 newer records verified on SQLite. |
| Planning | In progress | Deterministic role decomposition and DAG validation. No adaptive model-driven replanning or live reassignment. |
| Governance | Tested in part | Modified approval, duplicate approval, rejection, viewer permissions, workspace isolation and tool call limits covered. Cancellation races, recovery, hosted roles and broader adversarial scenarios need more tests. A simulated model request to an unauthorized tool was blocked. |
| Communication and artifacts | Tested | Six-word example produced three tool calls, two messages, three blackboard entries and a Markdown download matching the result. No model usage or billing data. |
| Evaluation | Tested | Literal substring check passed for “counts”. Benchmark API implemented but no comparative performance results collected. |
| Memory and knowledge | Tested in part | Retrieval isolation tested. Explicit agent assignments and lexical chunk retrieval. No PDF, DOCX, embeddings, Qdrant or ChromaDB. |
| Models | Tested in part | Live Apple Foundation Models (system-default) answered Rome. Token counts unavailable. OpenAI, Gemini, Anthropic, Groq, OpenRouter, custom endpoints and Ollama require separate live tests. JSON tool requests rely on model compliance. No streaming or fallback. |
| MCP | Tested in part | Local FastMCP discovery and allowlisted calls verified over Streamable HTTP. No third-party server tested. Stdio unavailable. |
| Scheduling | Tested in part | One-time and interval triggers plus timezone-aware cron after the first run. Colombo cron calculation verified. Inbound webhooks outstanding. |
| Database and infrastructure | In progress | Alembic baseline tested with fresh and existing SQLite databases. PostgreSQL and telemetry export unverified. |
| Deployment | Implemented | Web, API and worker Dockerfiles plus Compose. See GitHub Actions for container smoke results. Public hosting and demo hardening outstanding. |
| Optional runtime | Tested | CrewAI sequential scheduling verified with local tools and a live two-agent Apple inference run. The second agent received the first agent’s answer. Other strategies use LangGraph. |
| Distributed workers | Tested in part | A separate Celery worker returned a three-word count over Redis. Remote inference dispatch unverified. The API remains the single scheduler. |
| Sandbox | Implemented | Docker-only execution with explicit approval. Local tests verified fail-closed behavior and launch restrictions. Linux CI verified non-root execution with only loopback networking, no Docker socket and no inherited API key. No independent security assessment. |
| Connectors | Tested in part | Live public GitHub GET and read-only SQLite view tested. Other fixed REST endpoints, PostgreSQL and outbound webhooks need site-specific verification. See [extensions](docs/extensions.md). |
| Developer tools | In progress | REST, SSE, OpenAPI and browser playground available. SDK ran a word-count workflow. CLI installed and listed agents. Full command coverage, expanded documentation and dependency license inventory outstanding. |

The local service uses one event loop and a shared records table. Several history scans and list views have fixed limits. Do not use it for high-volume or untrusted multi-tenant workloads. Server configuration controls integration destinations. No independent security assessment has been performed.

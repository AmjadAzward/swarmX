# SwarmX delivery status

Local development release. The full specification remains in progress.

| Area | Status | Evidence or remaining work |
|---|---|---|
| FastAPI, SQLite and LangGraph | Tested | Loopback startup on macOS ARM64. Python 3.12. Ten pytest cases passed. |
| Next.js and React Flow | Tested | Production build and strict type checking passed. One Chromium test installed Document pulse, ran it, approved the report, checked download availability and opened replay. Visual graph editing needs browser coverage. |
| Agent and team creation | Tested | Local text operations in sequential, parallel, hierarchical, consensus, debate and dynamic graphs. These tests exercise routing, not model judgment. |
| Planning | In progress | Deterministic role decomposition and DAG validation. No adaptive model-driven replanning or live reassignment. |
| Governance | Tested in part | Modified approval, duplicate approval, rejection, viewer permissions, workspace isolation and tool call limits covered. Cancellation races, recovery, hosted roles and adversarial model responses need more tests. |
| Communication and artifacts | Tested | Six-word example produced three tool calls, two messages, three blackboard entries and a Markdown download matching the result. No model usage or billing data. |
| Evaluation | Tested | Literal substring check passed for “counts”. Benchmark API implemented but no comparative performance results collected. |
| Memory and knowledge | Implemented, untested | Explicit agent assignments and lexical chunk retrieval. No PDF, DOCX, embeddings, Qdrant or ChromaDB. |
| Models | Blocked for live tests | OpenAI, Gemini, Anthropic, Groq, OpenRouter, compatible endpoints and Ollama adapters implemented. No credentials or local model installed. JSON tool requests rely on model compliance. No provider streaming or fallback. |
| MCP | Implemented, untested | SDK Streamable HTTP discovery and approved calls. No configured server. Stdio and external SaaS connectors unavailable. |
| Scheduling | Implemented, untested | In-process interval and one-time triggers. No cron or webhook support. |
| Database and infrastructure | In progress | SQLAlchemy table creation. PostgreSQL untested. Alembic revisions, Redis, Celery, distributed workers and telemetry export outstanding. |
| Deployment | Blocked for Docker verification | Docker unavailable. Container definitions, public hosting and demo hardening outstanding. CI workflow pushed, remote result unverified. |
| Optional runtime | Unavailable | CrewAI adapter absent. Host code execution disabled. No secure sandbox installed. |
| Developer tools | In progress | REST, SSE, OpenAPI and browser playground available. Python SDK, CLI, expanded documentation and dependency license inventory outstanding. |

The local service uses one event loop and a shared records table. Several history scans and list views have fixed limits. Do not use it for high-volume or untrusted multi-tenant workloads. Server configuration controls integration destinations. No independent security assessment has been performed.

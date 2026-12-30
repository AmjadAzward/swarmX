# SwarmX

**Individual intelligence. Collective power.**

Build a team, connect its tasks and supervise execution from a live graph. SwarmX runs locally with Next.js, React Flow, FastAPI, LangGraph and SQLite. See [implementation status](IMPLEMENTATION_STATUS.md) for coverage against [the specification](info.md).

![Local document workflow awaiting approval](docs/command-center.png)

## Run locally

Install [uv](https://docs.astral.sh/uv/), Node.js 24 or later, npm and Make. Python 3.12 is selected in backend. No GPU, local model or cloud account is needed for document processing.

```sh
make setup
make dev
```

Open [the dashboard](http://127.0.0.1:3000/dashboard). Choose **Install & open Document pulse**, enter “Every word counts. Every word matters.” and preview the plan. Start execution, inspect the two branches, then approve the report. The text analysis counts six words. Download the Markdown or replay the timeline.

- **Agents** lets you select a built-in operation or configure a model. Local agents execute their operation directly and ignore natural-language instructions.
- **Teams** runs members in selection order or according to a strategy. Grant required tools again at team level. Hierarchical execution requires delegation on the leader.
- **Workflows** lets you add nodes, connect output ports to input ports and double-click edges to disconnect. Select a node to set an approval or input condition. Save, then run.
- **Evaluations** checks a literal reference against recorded results. **Benchmarks** compares runs with identical input. A match alone cannot establish factual accuracy.

## Configure integrations

Create an ignored .env in the repository root and restart the API. Use OPENAI_API_KEY, ANTHROPIC_API_KEY, GEMINI_API_KEY, GROQ_API_KEY or OPENROUTER_API_KEY. Alternatively run Ollama separately or set CUSTOM_URL and optionally CUSTOM_API_KEY for an OpenAI-compatible service. Include the API version path in custom URLs. Discover models under Providers and choose a model ID the endpoint supports. Paid calls may incur charges. Optional SWARM_PRICES is JSON keyed by provider/model with input and output USD per million tokens, source and effective date. Reservations are estimates.

For [MCP](https://github.com/modelcontextprotocol/python-sdk), register only trusted Streamable HTTP destinations on the server. For example, replace the endpoint and tool in this configuration before enabling it.

```dotenv
SWARM_MCP='{"catalog":{"enabled":false,"url":"https://example.invalid/mcp","tools":["lookup"]}}'
```

Use MCP_CATALOG_TOKEN for bearer authentication. Discover capabilities in MCP servers. Grant mcp.catalog.lookup to an agent and its group. External calls require review. Never paste credentials into prompts, documents or tool inputs.

## Development

The backend stores local records and artifact files under backend/.swarmx. Run one API process. Start the services manually in separate terminals with `cd backend && uv run uvicorn app.main:app` and `cd frontend && npm run dev`. The API initializes tables on startup. See [OpenAPI](http://127.0.0.1:8000/docs).

```sh
make test
make build
# With both services running
make verify-system
curl http://127.0.0.1:8000/api/v1/health
cd frontend && npx playwright install chromium && npm test
```

Keep local mode on loopback. Local workspace names organize data without authenticating users. The experimental hosted mode accepts SWARM_KEYS as a JSON map of random bearer keys (at least 24 characters) to objects with workspace and role fields. Allowed roles are owner, developer, operator, reviewer and viewer. Set SWARM_ORIGINS explicitly and set NEXT_PUBLIC_API_URL before building the web app. Use HTTPS. Public deployment needs further security review. Execution history contains inputs and outputs. Deleting a document does not remove prior execution records.

Contributions should include scoped tests, setup notes and no private data. Original code © 2026 Amjad Azward under [MIT](LICENSE). Dependencies retain their own licenses.

<div align="center">
<img src="frontend/app/icon.svg" alt="" width="68">

# SwarmX

**Individual intelligence. Collective power.**

[![SwarmX CI](https://github.com/AmjadAzward/swarmX/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/AmjadAzward/swarmX/actions/workflows/test.yml)
[![License MIT](https://img.shields.io/badge/license-MIT-8b5cf6)](LICENSE)
![Python](https://img.shields.io/badge/Python-3.12-3776AB)
![TypeScript](https://img.shields.io/badge/TypeScript-strict-3178C6)

[Quickstart](#run-locally) · [Integrations](#configure-integrations) · [Python & CLI](#python-and-cli) · [Docker](#docker-compose) · [Feature status](IMPLEMENTATION_STATUS.md)

</div>

Build a team, connect its tasks and supervise execution from a live graph. SwarmX runs locally with Next.js, React Flow, FastAPI, LangGraph and SQLite. See [implementation status](IMPLEMENTATION_STATUS.md) for coverage against [the specification](info.md).

![Local document workflow awaiting approval](docs/command-center.png)

## How it works

An execution keeps its own copy of the plan and agent settings. Follow each handoff on the canvas, inspect the data behind an approval, then replay the recorded events without calling the tools again.

```mermaid
flowchart LR
  UI[Next.js + React Flow] <-->|REST and live events| API[FastAPI]
  SDK[Python client and CLI] --> API
  API --> G[LangGraph scheduler]
  G --> P{Policy and budgets}
  P --> M[Model providers]
  P --> T[Local operations]
  P --> H[Human review]
  H --> MCP[MCP tools]
  G --> D[(Run history and artifacts)]
```

| Goal | Where to start |
| --- | --- |
| Run independent analyses at once | Choose a parallel team or draw separate branches |
| Review conflicting proposals | Assign a lead in consensus or debate mode |
| Control external actions | Limit tools on the agent and workflow, then review individual MCP requests |
| Diagnose a failure | Inspect task states, event payloads and usage in Command center |
| Compare approaches | Run the same objective twice and apply one reference in Benchmarks |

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

## Revise and compare a run

1. Choose **Load text file** on the run form to import UTF-8 text, Markdown, CSV, JSON, JSONL or logs. The browser loads the contents into the editable input. The limit is 16,000 characters and 64,000 bytes. Previewing or starting sends the input to the API.
2. Open **Executions** and filter recent runs by status, runtime or search text. Open a finished run and choose **Edit and rerun**. SwarmX keeps the original and loads the latest saved configuration.
3. Edit the input and choose **Preview plan**. Review the current agents, permissions and budgets before starting. If the configuration changes, preview again. Starting can repeat external actions and incur charges. Each run needs its own approvals.
4. Open **Compare runs** to see both outputs, elapsed time, call counts, budget tokens and estimated costs where available. A rerun selects its original automatically. Highlights identify lines absent from the other output. Reordered lines and duplicate counts are not highlighted.
5. Choose **Download ZIP** to export the execution snapshot, event history in JSON Lines format, artifact manifest and available Markdown files. Artifact contents are checked against their stored hashes. The archive can contain private inputs, prompts and results. Keep it in a trusted location.

## Optional runtimes and integrations

[Set up Apple on-device inference, CrewAI, distributed workers, isolated Python and fixed service connectors](docs/extensions.md). The default installation runs LangGraph locally. The optional CrewAI adapter supports sequential teams.

## Configure integrations

Create an ignored .env in the repository root and restart the API. Use OPENAI_API_KEY, ANTHROPIC_API_KEY, GEMINI_API_KEY, GROQ_API_KEY or OPENROUTER_API_KEY. Alternatively run Ollama separately or set CUSTOM_URL and optionally CUSTOM_API_KEY for an OpenAI-compatible service. Include the API version path in custom URLs. Discover models under Providers and choose a model ID the endpoint supports. Paid calls may incur charges. Optional SWARM_PRICES is JSON keyed by provider/model with input and output USD per million tokens, source and effective date. Reservations are estimates.

For [MCP](https://github.com/modelcontextprotocol/python-sdk), register only trusted Streamable HTTP destinations on the server. For example, replace the endpoint and tool in this configuration before enabling it.

```dotenv
SWARM_MCP='{"catalog":{"enabled":false,"url":"https://example.invalid/mcp","tools":["lookup"]}}'
```

Use MCP_CATALOG_TOKEN for bearer authentication. Discover capabilities in MCP servers. Grant mcp.catalog.lookup to an agent and its group. External calls require review. Never paste credentials into prompts, documents or tool inputs.

## Python and CLI

From the repository root with the API running, install the client into a virtual environment.

```sh
uv venv .venv
uv pip install ./sdk/python
source .venv/bin/activate
swarmx agents list
swarmx workflows list
swarmx approvals list
```

This example creates a local text processor, runs it and prints the recorded result.

```python
from swarmx import SwarmXClient

client = SwarmXClient()
agent = client.agents.create(
    name="Word counter", role="Analyst", provider="local",
    model="text.metrics", tools=["text.metrics"],
)
run = client.executions.start(agent_id=agent.id, objective="Every word counts.")
result = client.executions.wait(run.id)
print(result.status, result.get("result"))
```

Waiting returns when a run pauses for review. Inspect pending approvals before deciding. Set SWARM_URL, SWARM_KEY and SWARM_WORKSPACE for a different connection.

```sh
swarmx run --team TEAM_ID --objective "Review the supplied notes"
swarmx executions logs RUN_ID
swarmx approvals approve APPROVAL_ID
swarmx artifacts download ARTIFACT_ID
```

## Docker Compose

The two-container profile is experimental. Stop local services first. Copy [.env.example](.env.example) to .env if you do not already have one. Replace REPLACE_ME with the output of `openssl rand -hex 32`. Keep the key private. Run `make docker-up`, open [Settings](http://127.0.0.1:3000/settings) and enter that key. The API stores data in the workspace volume. Use `make docker-down` to stop the services and keep the volume.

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


## Troubleshooting and contributions

- **Offline dashboard** — check the API health URL, the selected workspace and the allowed browser origin. Restart the API after editing .env.
- **Rejected plan** — check for missing agent IDs, cycles, archived records or a local operation missing from the workflow allowlist.
- **Waiting execution** — inspect Approvals before retrying. A newly started run can repeat external actions.
- **Missing model** — verify the provider environment variable and use Discover. The local tools work independently of model services.

Open a focused pull request with a reproducible example and the relevant test results. Priorities include stronger recovery tests, provider interoperability and deployment validation. See [the delivery tracker](IMPLEMENTATION_STATUS.md) for remaining work.

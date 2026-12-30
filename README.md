<div align="center">

<a href="#run-your-first-workflow"><img src="docs/assets/banner.svg" alt="SwarmX — Individual intelligence. Collective power." width="100%" /></a>

[**Quick start**](#quick-start) · [Run your first workflow](#run-your-first-workflow) · [Workspace gallery](#workspace-gallery) · [Compare two runs](#compare-two-runs) · [**Python and CLI**](#python-and-cli) · [Deployment](#docker-compose)

[![Next.js 16](https://img.shields.io/badge/Next.js-16-101936?style=for-the-badge&logo=nextdotjs&logoColor=white)](frontend/app)
[![TypeScript 5.9](https://img.shields.io/badge/TypeScript-5.9-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](frontend/tsconfig.json)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](backend/pyproject.toml)
[![FastAPI 0.170](https://img.shields.io/badge/FastAPI-0.170-087A72?style=for-the-badge&logo=fastapi&logoColor=white)](backend/app/main.py)

[![LangGraph 1.3](https://img.shields.io/badge/LangGraph-1.3-6245B5?style=for-the-badge)](backend/app/runtime.py)
[![React Flow 12](https://img.shields.io/badge/React_Flow-12-285576?style=for-the-badge)](frontend/app/Network.tsx)
[![MCP Streamable HTTP](https://img.shields.io/badge/MCP-Streamable_HTTP-087A72?style=for-the-badge)](backend/app/tools.py)
[![MIT license](https://img.shields.io/badge/License-MIT-6545BB?style=for-the-badge)](LICENSE)

</div>

# SwarmX

**SwarmX** is a self-hosted workspace for building and supervising AI agent teams, created by [Amjad Azward](https://github.com/AmjadAzward). Connect tasks on a canvas, decide which tools each agent can use, and pause a run for human review. When a result looks surprising, follow the recorded handoffs back to the input that produced it.

The first workflow runs entirely on your CPU with SQLite and three local text operations. You can try planning, parallel execution, approvals and replay without a model download, API key or cloud account.

[![SwarmX dashboard showing the Document pulse workflow and two recorded executions](docs/assets/dashboard.png)](docs/assets/dashboard.png)

## Quick start

Install [uv](https://docs.astral.sh/uv/), **Node.js 24 with npm**, and **Make**. Setup selects Python 3.12. Cloning the private repository requires GitHub access.

```sh
git clone https://github.com/AmjadAzward/swarmX.git
cd swarmX
make setup
make dev
```

Open the [local dashboard](http://127.0.0.1:3000/dashboard). Once the API starts, you can also open the [interactive API reference](http://127.0.0.1:8000/docs) and [health check](http://127.0.0.1:8000/api/v1/health).

> [!IMPORTANT]
> Local mode assumes one trusted user. Keep both services on loopback. Workspace names organize projects without authenticating users. Execution history can retain inputs and outputs after you delete a source document.

## Run your first workflow

1. On **Dashboard**, choose **Install & open Document pulse**.
2. Enter `Every word counts. Every word matters.` and choose **Preview plan**. The text analyst counts words while the keyword analyst measures word frequency. The report builder depends on both.
3. Choose **Start execution**. Select each analyst on the graph to inspect its output.
4. Review the report builder’s assignment and choose **Approve**. SwarmX combines both results into a Markdown report.
5. Choose **Download** to save the report or **Replay** to inspect the recorded timeline. Moving the replay slider never calls a model or tool.

You can also install the example with `make seed` while the API is running. Open **Workflows** to run it with your own text.

## Manage your workspace

- **Dashboard** remembers the workflow you select for each workspace in this browser. Use **Edit workflow** or **Run workflow** above the graph. Counts cover the whole workspace, including archived definitions. The recent list shows the latest five executions.
- **Approvals** shows pending requests in deadline order. The dashboard shows the first three. Choose **Review** to open the run and inspect the exact request before acting. The sidebar badge refreshes every eight seconds while the workspace is open.
- **Settings** lets you test a connection before saving. A successful test shows the workspace and role. **Connect** checks again before changing the active connection. An already open tab keeps its workspace until reload. Use **Forget key** to clear a hosted session key.
- **Check system** in Settings displays API host memory, Python and Node versions, database type, worker configuration and available Ollama models. It does not send an inference request.

## Workspace gallery

Select a screenshot to open it at full size.

| **Workflow editor** | **Approval request** |
| --- | --- |
| [![Two parallel analysis nodes feeding the report builder](docs/assets/editor.png)](docs/assets/editor.png) | [![Report builder settings with Reject and Approve controls](docs/assets/approval.png)](docs/assets/approval.png) |
| Drag between ports to connect tasks. Select a node to edit its assignment or require approval. | Inspect the agent, request and expiration time before deciding whether to continue. |
| **Completed execution** | **Run comparison** |
| [![Completed Document pulse graph with the Markdown deliverable below it](docs/assets/execution.png)](docs/assets/execution.png) | [![Side-by-side word counts and highlighted differences in two reports](docs/assets/comparison.png)](docs/assets/comparison.png) |
| Inspect the completed branches, download the report or return to the original input. | Compare elapsed time, calls and differences between two recorded outputs. |

## Compare two runs

Open the completed execution and choose **Edit and rerun**. Append ` Every word helps.` to the original input. Preview the current configuration, start the new run and approve the report again. Choose **Compare runs** to see the original alongside the revision.

The two executions in the gallery produced these results.

| Measurement | Original | Revised |
| --- | ---: | ---: |
| Words | 6 | 9 |
| Unique words | 4 | 5 |
| Characters, including spaces and punctuation | 38 | 56 |
| Occurrences of “every” | 2 | 3 |
| Tool calls | 3 | 3 |
| Model calls | 0 | 0 |

Only “helps” was new to the vocabulary. The [local text tools](backend/app/tools.py) count words without regard to case. The keyword list includes up to 12 terms longer than three characters.

<details>
<summary><strong>Use your own files, find earlier runs and export results</strong></summary>

- **Load text file** accepts UTF-8 text, Markdown, CSV, JSON, JSONL and logs. The editable input accepts up to 16,000 characters and 64,000 bytes. Previewing or starting sends the input to the API.
- **Executions** filters recent runs by status, runtime, name, input, ID, strategy or error.
- **Edit and rerun** uses the latest saved configuration. A change after preview requires another review. Starting again can repeat external actions and incur charges. Approvals belong to one execution.
- **Compare runs** highlights lines present in only one output. It does not flag changes in line order or duplicate counts. Cost figures are estimates where pricing is configured.
- **Download ZIP** includes the execution snapshot, JSON Lines event history, artifact manifest and available Markdown files. SwarmX checks artifact hashes before export. Keep archives private because they may contain prompts and sensitive data.

</details>

<details>
<summary><strong>Choose a team strategy and set permissions</strong></summary>

| Goal | Starting point |
| --- | --- |
| Pass a draft from writer to editor | Use a sequential team. Members run in selection order. |
| Collect independent analyses | Use a parallel team or draw separate branches. |
| Delegate work to specialists | Choose hierarchical execution and enable delegation on the leader. |
| Compare proposals or revise a draft | Choose consensus for a lead review or debate for a critique and revision. |
| Pick a member based on the objective | Choose dynamic routing for keyword matching against responsibilities. |
| Check outputs against a reference | Use **Evaluations** for literal matches or **Benchmarks** for runs with identical inputs. A match alone cannot establish factual accuracy. |

In **Agents**, select a built-in operation or configure a model. Local agents execute their selected operation directly and ignore natural-language instructions. Grant required tools to both the agent and its team or workflow. In **Workflows**, double-click an edge to disconnect it and select a task to set an input condition.

</details>

## Python and CLI

Install the [Python client](sdk/python) from the repository root while the API is running.

```sh
uv venv .venv
uv pip install ./sdk/python
source .venv/bin/activate
swarmx agents list
swarmx workflows list
swarmx approvals list
```

Run this example in the activated environment to create a local agent and count three words.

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

The wait call also returns when a run pauses for review. Inspect pending requests before approving. Replace the IDs below with IDs from your workspace. For another connection, set `SWARM_URL`, `SWARM_KEY` and `SWARM_WORKSPACE`.

```sh
swarmx run --team TEAM_ID --objective "Review the supplied notes"
swarmx executions logs RUN_ID
swarmx approvals approve APPROVAL_ID
swarmx artifacts download ARTIFACT_ID
```

## Configure integrations

The default installation runs LangGraph locally. To use a model, configure the backend in an ignored `.env` file at the repository root, restart the API and choose **Discover** under **Providers**. Select a model ID returned by your endpoint.

| Provider | Configuration |
| --- | --- |
| OpenAI, Anthropic, Gemini | `OPENAI_API_KEY`, `ANTHROPIC_API_KEY` or `GEMINI_API_KEY` |
| Groq, OpenRouter | `GROQ_API_KEY` or `OPENROUTER_API_KEY` |
| Ollama | Start Ollama separately. Override `OLLAMA_URL` if needed. |
| OpenAI-compatible endpoint | Set `CUSTOM_URL` including the API version path and optionally `CUSTOM_API_KEY`. |
| Apple Foundation Models | On supported Apple silicon Macs with macOS 26, Swift and Apple Intelligence available, select `apple` and `system-default`. |

> [!NOTE]
> External providers may receive your inputs and charge for usage. Optional `SWARM_PRICES` accepts JSON keyed by `provider/model` with `input` and `output` rates in USD per million tokens, a source and an effective date. Budget reservations are estimates.

<details>
<summary><strong>Connect an MCP server</strong></summary>

Register only trusted Streamable HTTP endpoints. Replace the example endpoint and tool before enabling this entry in `.env`.

```dotenv
SWARM_MCP='{"catalog":{"enabled":false,"url":"https://example.invalid/mcp","tools":["lookup"]}}'
```

Use `MCP_CATALOG_TOKEN` for bearer authentication. Restart the API and discover capabilities under **MCP servers**. Allow `mcp.catalog.lookup` on the agent and its team or workflow. External calls require approval. Keep credentials out of prompts, documents and tool inputs.

</details>

See [optional execution services](docs/extensions.md) for live model checks, sequential CrewAI teams, Redis and Celery workers, isolated Python execution and fixed service connectors.

## Architecture

```mermaid
flowchart LR
  UI[Next.js workspace] <-->|REST and live events| API[FastAPI]
  SDK[Python SDK and CLI] --> API
  API --> R[LangGraph or sequential CrewAI]
  R --> P{Policy and budgets}
  P --> L[Local operations and models]
  P --> W[Optional Redis and Celery workers]
  P --> H[Human review]
  H --> T[MCP, connectors and sandbox]
  R --> DB[(Run history and artifacts)]
```

| Layer | Implementation |
| --- | --- |
| [Workspace](frontend/app) | Next.js App Router, React, TypeScript, React Flow and Recharts |
| [API](backend/app/main.py) | FastAPI, Pydantic, REST and server-sent events |
| [Execution](backend/app/runtime.py) | LangGraph, optional [CrewAI](backend/app/crew.py), task dependencies and checkpoints |
| [Permissions](backend/app/session.py) | Tool allowlists, approvals, timeouts and execution budgets |
| [Storage](backend/app/store.py) | SQLAlchemy, SQLite by default, Alembic migrations and filesystem artifacts |

## Setup options and testing

[![SwarmX CI](https://github.com/AmjadAzward/swarmX/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/AmjadAzward/swarmX/actions/workflows/test.yml)

| Command | Purpose |
| --- | --- |
| `make setup` | Install the lightweight backend and frontend from lockfiles. |
| `make doctor` | Check local configuration offline without printing secrets or testing credentials. |
| `make doctor-docker` | Check Docker CLI availability and authentication settings from the development environment. |
| `make dev` | Start the local web app and API. |
| `make seed` | Install Document pulse through the running API. |
| `make migrate` | Apply database migrations. |
| `make verify-system` | Check the running API’s hardware and local provider report. |
| `make test` | Run backend tests and TypeScript checks. |
| `make build` | Build the production frontend. |
| `cd frontend && npx playwright install chromium && npm test` | Exercise both running services in Chromium. |

To start the services separately, run `cd backend && uv run uvicorn app.main:app` and `cd frontend && npm run dev` in separate terminals. Use one API process. The API initializes tables at startup and stores local records and artifacts in `backend/.swarmx`.

## Docker Compose

Stop local services first. If you do not already have a root `.env`, copy [.env.example](.env.example) to `.env`. Uncomment the `SWARM_KEYS` line and replace `REPLACE_ME` with the output of `openssl rand -hex 32`. Keep that key private.

```sh
make docker-up
docker compose logs -f api
```

Open [Settings](http://127.0.0.1:3000/settings) and enter the key. Run `make docker-down` to stop the services and retain the workspace volume. For the [distributed profile](docs/extensions.md#distributed-execution), use `make workers-up` and `make workers-down` instead.

<details>
<summary><strong>Hosted access and troubleshooting</strong></summary>

Hosted mode is experimental. Set `SWARM_KEYS` to a JSON map of random bearer keys of at least 24 characters to objects with `workspace` and `role` fields. Roles are `owner`, `developer`, `operator`, `reviewer` and `viewer`. Set `SWARM_ORIGINS` explicitly and configure `NEXT_PUBLIC_API_URL` before building the frontend. Use HTTPS. Public deployment needs further security review.

| Symptom | What to check |
| --- | --- |
| Dashboard offline | Check the [health endpoint](http://127.0.0.1:8000/api/v1/health), workspace and browser origin. Restart the API after editing `.env`. |
| Rejected plan | Look for missing agent IDs, cycles, archived records or a missing tool grant. |
| Waiting execution | Inspect **Approvals** before retrying. A fresh execution can repeat external actions. |
| Missing model | Verify the provider configuration and choose **Discover**. Local text operations work independently of model services. |

</details>

## Documentation and roadmap

- [Implementation status](IMPLEMENTATION_STATUS.md) tracks tested features, unverified integrations and remaining work against the [project specification](info.md).
- [Extensions guide](docs/extensions.md) covers additional services, their permissions and deployment limits.
- [GitHub Actions](https://github.com/AmjadAzward/swarmX/actions/workflows/test.yml) runs application and container checks. The [workflow file](.github/workflows/test.yml) lists the commands.

Contributions are welcome. Include a reproducible example, setup notes and relevant test results in a focused pull request. Keep private data out of fixtures and screenshots. Current priorities include recovery testing, provider interoperability and deployment validation.

## License

Original SwarmX code © 2026 [Amjad Azward](https://github.com/AmjadAzward), released under the [MIT License](LICENSE). Third-party dependencies retain their own licenses.

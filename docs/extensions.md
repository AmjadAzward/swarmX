# Optional execution services

Install optional Python dependencies with `cd backend && uv sync --locked --extra crew --extra worker`. For this environment, use `.venv/bin/uvicorn app.main:app` from backend and `npm run dev` from frontend. A plain `uv sync` restores the lightweight dependency set.

## Real inference

On Apple silicon with macOS 26, Swift and an available Apple Intelligence model, select **apple** and **system-default**. Discovery runs a local availability check. This adapter starts Swift for each request and stays on the API host. It reports no provider token counts. Budget reservations remain visible. Use a short prompt and output limit because the system model has limited context.

From the root, run the following checks individually. With no model argument, the script lists models. Supplying a model sends one real prompt and can incur charges.

```sh
backend/.venv/bin/python scripts/verify-provider.py apple system-default
backend/.venv/bin/python scripts/verify-provider.py ollama
backend/.venv/bin/python scripts/verify-provider.py openai
```

The same command accepts anthropic, custom, gemini, groq and openrouter. See the [configuration guide](../README.md#configure-integrations) for credential names.

## CrewAI

Create a team, select CrewAI, choose sequential execution and add agents in order. CrewAI schedules managed tasks. Each call uses SwarmX for context assembly, provider access, tool policy, budget enforcement, handoffs and persistence. A CrewAI run does not start a LangGraph graph. The adapter disables native code execution, telemetry, delegation and independent model calls. Use LangGraph for other strategies. Converting a preview into a visual workflow creates a LangGraph workflow.

## Distributed execution

For Docker, configure .env as described in the README. Replace the basic Compose command with `make workers-up`. Stop with `make workers-down`. Scale with `docker compose -f docker-compose.yml -f compose.workers.yml up -d --scale worker=2`. Keep a single API scheduler. Worker images need their own model credentials. The broker stays on an internal network.

For separate hosts, install the worker extra and set SWARM_REDIS to the same dedicated private Redis URL for the API and workers. Start workers from backend with `.venv/bin/celery -A app.worker:app worker --concurrency=2 --loglevel=WARNING`. Configure the same model URLs, prices and deny list. Keep Redis inaccessible to untrusted clients. Use authenticated TLS connections between hosts. Queue messages can contain prompts, documents and tool results. Redis is a trusted runtime component.

Workers process built-ins and remote model calls. The API retains approval authority, storage, scheduling, Apple inference, MCP, external connectors and isolated code execution. Cancellation revokes queued requests on a best-effort basis. It cannot undo an in-flight provider call. Check provider billing after timeouts.

## Python sandbox

Disabled by default. Only enable on a trusted, dedicated Docker host with resource controls. The API must have access to the Docker CLI. Do not mount a Docker socket into the API or worker containers. The bundled Compose deployment leaves Python execution disabled.

Pre-pull a reviewed Python image and set SWARM_SANDBOX_IMAGE to its immutable repository digest, for example the value from `docker image inspect python:3.12-slim --format '{{index .RepoDigests 0}}'`. Restart the host API. Assign sandbox.python to a local tool agent and grant it on its workflow. Input is Python source. Review the exact code before approving. Secrets in the source or output can enter execution history.

Each request uses a disposable non-root container, read-only root, temporary storage, no external network, no host mounts or forwarded secrets, dropped capabilities, and limits on memory, processes, CPU, output and time. The container shares a kernel with the Docker host. This is unsuitable for hostile multi-tenant workloads. Docker daemon access is privileged. No host interpreter fallback exists.

## Fixed service connectors

Configure SWARM_CONNECTORS as JSON in .env. Use the tools list to confirm registration. For example, enable just the entries intended for this server.

```dotenv
SWARM_CONNECTORS='{"repo":{"enabled":false,"service":"github","url":"https://api.github.com/repos/AmjadAzward/swarmX","description":"Read repository metadata"},"counts":{"enabled":false,"service":"sqlite","path":"/srv/reports.db","view":"daily_counts","description":"Read daily counts"}}'
```

A model agent needs connector.repo or connector.counts on both its own and its group's tool lists. Reads accept an empty argument object. Each call requires human approval. The operator defines the destination and description. Do not put credentials in URLs. Review the remote data before granting access since it can be returned to the configured model.

| Service | Allowed destination or data source |
| --- | --- |
| github, gitlab | api.github.com, gitlab.com |
| drive, gmail | www.googleapis.com, gmail.googleapis.com |
| slack, teams | slack.com, graph.microsoft.com |
| notion, trello | api.notion.com, api.trello.com |
| jira | Tenant under atlassian.net |
| rest, webhook | Operator-selected fixed HTTPS URL |
| sqlite, postgres | One named database view, up to 100 rows |

HTTP services perform one fixed GET except webhook, which POSTs a JSON object with a single text field. Only configure side-effect-free GET endpoints. Redirects and model-provided URLs are disallowed. For bearer authentication set SWARM_CONNECTOR_REPO_TOKEN for the example or replace REPO with the uppercase connector ID. Set auth to false only for an unauthenticated endpoint. Notion requires a version field. Use least-privilege tokens. These adapters do not implement OAuth flows, refresh, pagination or provider-specific write operations. The interval field sets a minimum number of seconds between calls per API process, default five.

For postgres set SWARM_CONNECTOR_COUNTS_DSN for a connector named counts and grant only SELECT on the designated view. SQLite uses a read-only file connection. Never expose the internal application database through a connector.

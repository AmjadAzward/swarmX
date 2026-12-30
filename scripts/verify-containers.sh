#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ -e .env ]]; then echo 'Run inside a clean checkout without .env'; exit 1; fi
umask 077
key=$(openssl rand -hex 32)
printf "SWARM_KEYS='{\"%s\":{\"workspace\":\"smoke\",\"role\":\"owner\"}}'\n" "$key" > .env
root=$PWD
compose=(docker compose -p "swarmx-ci-${key:0:10}" -f docker-compose.yml -f compose.workers.yml)
cleanup() {
  local status=$?
  cd "$root"
  if (( status )); then "${compose[@]}" logs --tail 40 api worker || true; fi
  "${compose[@]}" down -v || true
  rm -f .env
}
trap cleanup EXIT
"${compose[@]}" config --quiet
"${compose[@]}" up -d --build redis worker api
export SWARM_KEY="$key"
curl -fsS --retry 30 --retry-delay 1 --retry-all-errors -H "Authorization: Bearer $key" http://127.0.0.1:8000/api/v1/health
PYTHONPATH=sdk/python python3 - <<'PY'
from swarmx import SwarmXClient
client=SwarmXClient()
agent=client.agents.create(name="Worker",role="Test",provider="local",model="text.uppercase",tools=["text.uppercase"])
run=client.executions.start(agent_id=agent.id,objective="distributed")
result=client.executions.wait(run.id,timeout=40)
assert result.get("result")=="DISTRIBUTED",result.get("error")
assert any(e.type=="worker.queued" for e in client.executions.call("GET",run.id,"events"))
print("Celery worker verified")
PY
docker pull python:3.12-slim
export SWARM_SANDBOX_IMAGE=$(docker image inspect python:3.12-slim --format '{{index .RepoDigests 0}}')
cd backend
uv run python - <<'PY'
import asyncio
from app.sandbox import run
source="""import os,socket
assert os.getuid()==65534
assert not os.path.exists('/var/run/docker.sock')
assert 'SWARM_KEY' not in os.environ
assert {x[1] for x in socket.if_nameindex()}=={'lo'}
print('isolated')"""
assert asyncio.run(run(source)).strip()=="isolated"
print("Docker isolation verified")
PY

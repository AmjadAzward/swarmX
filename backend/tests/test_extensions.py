import asyncio
import json
import sqlite3
import pytest
from jsonschema import ValidationError


@pytest.mark.asyncio
async def test_sandbox_requires_isolation(monkeypatch):
    from app import sandbox, tools

    monkeypatch.setattr(sandbox.shutil, "which", lambda x: None)
    monkeypatch.setenv("SWARM_SANDBOX_IMAGE", "python@sha256:" + "a" * 64)
    assert "sandbox.python" not in tools.registry()
    with pytest.raises(PermissionError):
        await sandbox.run("print(1)")
    monkeypatch.setattr(sandbox.shutil, "which", lambda x: "docker")
    cmd = sandbox.command("test")
    assert {
        "--network=none",
        "--read-only",
        "--cap-drop=ALL",
        "--pull=never",
        "--pids-limit=12",
        "--memory=96m",
        "--user=65534:65534",
    } <= set(cmd)
    assert tools.registry()["sandbox.python"]["approval"]


@pytest.mark.asyncio
async def test_sqlite_view(tmp_path, monkeypatch):
    from app import connectors, tools

    path = tmp_path / "sample.db"
    db = sqlite3.connect(path)
    db.execute("create view counts as select 7 as total")
    db.close()
    cfg = {
        "service": "sqlite",
        "path": str(path),
        "enabled": True,
        "description": "Counts",
        "view": "counts",
    }
    monkeypatch.setattr(connectors, "connections", {"data": cfg})
    assert tools.registry()["connector.data"]["approval"]
    with pytest.raises(ValidationError):
        await tools.execute("connector.data", {"sql": "invalid"})
    assert json.loads(await tools.execute("connector.data", {})) == [{"total": 7}]
    cfg["view"] = "bad name"
    with pytest.raises(ValueError):
        connectors.registry()


@pytest.mark.asyncio
async def test_service_scope(monkeypatch):
    import httpx
    from app import connectors

    cfg = {
        "service": "github",
        "url": "https://api.github.com/repos/example/demo",
        "enabled": True,
        "description": "Repo metadata",
    }
    monkeypatch.setattr(connectors, "connections", {"repo": cfg})
    monkeypatch.setenv("SWARM_CONNECTOR_REPO_TOKEN", "test-only")
    client = httpx.AsyncClient

    def responder(request):
        assert request.method == "GET" and str(request.url) == cfg["url"]
        assert request.headers["authorization"] == "Bearer test-only"
        return httpx.Response(200, text="test-only")

    monkeypatch.setattr(
        httpx, "AsyncClient", lambda **kw: client(transport=httpx.MockTransport(responder), **kw)
    )
    with pytest.raises(ValidationError):
        await connectors.execute("connector.repo", {"url": "https://example.com"})
    assert await connectors.execute("connector.repo", {}) == "[redacted]"
    cfg["url"] = "https://example.com"
    with pytest.raises(ValueError):
        connectors.registry()


@pytest.mark.asyncio
async def test_crew_runtime():
    from importlib.util import find_spec

    if not find_spec("crewai"):
        pytest.skip("Optional crew extra missing")
    from app.models import Agent, Team, Run
    from app.runtime import jobs, start
    from app.store import Store, uid, schema, engine

    schema.create_all(engine)
    store = Store(uid())
    ids = []
    for i in range(2):
        agent = Agent(
            name=f"Processor {i}",
            role=f"Analyst {i}",
            provider="local",
            model="text.uppercase",
            tools=["text.uppercase"],
        )
        ids.append(store.add("agents", agent.model_dump())["id"])
    team = Team(name="Pair", agent_ids=ids, runtime="crewai", tools=["text.uppercase"])
    row = store.add("teams", team.model_dump())
    run = start(store, Run(team_id=row["id"], objective="hello"))
    await asyncio.wait_for(jobs[run["id"]][1], 30)
    assert run["status"] == "completed" and run["result"] == "HELLO"
    assert store.list("messages")[0]["recipient"] == ids[1]

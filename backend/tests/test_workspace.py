import os
import tempfile
import time
import pytest

tmp = tempfile.TemporaryDirectory()
os.environ.update(
    SWARM_DATA=tmp.name, SWARM_KEYS="{}", SWARM_MCP="{}", SWARM_DENY="", SWARM_PRICES="{}"
)
os.environ.pop("DATABASE_URL", None)
from fastapi.testclient import TestClient
from app.main import app
from app.store import uid


@pytest.fixture
def api():
    with TestClient(
        app,
        base_url="http://testserver/api/v1/",
        headers={"X-Workspace": uid(), "Content-Type": "application/json"},
    ) as client:
        yield client


def until(api, rid, status="completed"):
    for _ in range(250):
        r = api.get("executions/" + rid).json()
        if r["status"] == status:
            return r
        if r["status"] in ("completed", "failed", "cancelled"):
            break
        time.sleep(0.02)
    raise AssertionError(str(r)[:2400])


def test_document(api):
    w = api.post("seed", json={}).json()
    data = dict(workflow_id=w["id"], objective="Every word counts. Every word matters.")
    run = api.post("executions", json=data, headers={"Idempotency-Key": "same"}).json()
    rid = run["id"]
    assert (
        api.post("executions", json=data, headers={"Idempotency-Key": "same"}).json()["id"] == rid
    )
    until(api, rid, "waiting")
    pending = api.get("approvals").json()[0]
    assert not api.get("artifacts").json()
    path = "approvals/" + pending["id"] + "/approve"
    assert api.post(path, json={"params": {"bypass": True}}).status_code == 400
    assert api.post(path, json={}).is_success
    assert api.post(path, json={}).status_code == 409
    result = until(api, rid)
    assert '"words": 6' in result["result"] and result["tool_calls"] == 3
    assert len(api.get("messages").json()) == 2
    assert len(api.get("blackboard").json()) == 3
    artifact = api.get("artifacts").json()[0]
    url = "artifacts/" + artifact["id"] + "/download"
    assert api.get(url).text == result["result"]
    for p in [
        url,
        "executions/" + rid,
        "executions/" + rid + "/events",
        "approvals/" + pending["id"],
    ]:
        assert api.get(p, headers={"X-Workspace": "outsider"}).status_code == 404
    assert (
        api.post("evaluations", json=dict(executions=[rid], reference="counts")).json()["score"]
        == 1
    )
    events = api.get(f"executions/{rid}/events").json()
    assert events[-1]["type"] == "execution.completed"
    assert (
        "execution.completed" in api.get(f"executions/{rid}/stream?offset={len(events) - 1}").text
    )


def test_graph(api):
    w = api.post("seed", json={}).json()
    path = "workflows/" + w["id"]
    for dep in ["t3", "absent"]:
        w["tasks"][0]["dependencies"] = [dep]
        assert api.patch(path, json={"tasks": w["tasks"]}).status_code == 422
    assert api.patch(path, json={"tools": []}).status_code == 422
    assert api.patch(path, json={"max_tasks": 1}).status_code == 422
    assert api.patch(path, json={"max_tools": 1}).json()["version"] == 2
    assert len(api.get(path + "/versions").json()) == 2
    run = api.post("executions", json=dict(workflow_id=w["id"], objective="sample")).json()
    assert until(api, run["id"], "failed")["tool_calls"] == 1


def test_permissions(api, monkeypatch):
    from app import access

    key = uid()
    monkeypatch.setattr(access, "KEYS", {key: {"role": "viewer", "workspace": "demo"}})
    assert api.get("agents").status_code == 401
    api.headers.update({"Authorization": "Bearer " + key})
    assert api.get("health").json()["workspace"] == "demo"
    assert api.post("seed", json={}).status_code == 403
    assert api.get("health", headers={"Origin": "https://untrusted.invalid"}).status_code == 403


@pytest.mark.parametrize(
    "strategy,count",
    [
        ("sequential", 2),
        ("parallel", 2),
        ("hierarchical", 3),
        ("consensus", 2),
        ("debate", 3),
        ("dynamic", 1),
    ],
)
def test_team(api, strategy, count):
    ids = []
    for role in ["Lead", "Worker"]:
        agent = api.post(
            "agents",
            json=dict(
                name=role,
                role=role,
                provider="local",
                model="text.uppercase",
                tools=["text.uppercase"],
                delegate=role == "Lead",
            ),
        ).json()
        ids.append(agent["id"])
    team = api.post(
        "teams", json=dict(name="Team", agent_ids=ids, strategy=strategy, tools=["text.uppercase"])
    ).json()
    r = api.post("executions", json=dict(team_id=team["id"], objective="hello")).json()
    result = until(api, r["id"])
    assert result["tool_calls"] == count and "HELLO" in result["result"]


def test_reject(api):
    w = api.post("seed", json={}).json()
    rid = api.post("executions", json=dict(workflow_id=w["id"], objective="sample")).json()["id"]
    until(api, rid, "waiting")
    aid = api.get("approvals").json()[0]["id"]
    assert api.post("approvals/" + aid + "/reject", json={}).is_success
    until(api, rid, "cancelled")
    assert not api.get("artifacts").json()


def test_model_policy_and_retrieval(api, monkeypatch):
    from app import providers
    import json

    calls = []

    async def fake_model(agent, system, data):
        calls.append(json.loads(data))
        return '{"tool":"mcp.unknown.write","args":{}}', dict(
            input=30, output=12, estimated_usd=None
        )

    monkeypatch.setattr(providers, "invoke", fake_model)
    agent = api.post(
        "agents",
        json=dict(name="Reader", role="Reader", provider="custom", model="test", memory=True),
    ).json()
    id = agent["id"]
    for label, ids in [("allowed", [id]), ("private", [])]:
        assert api.post(
            "memory", json=dict(name=label, agent_ids=ids, content="document " + label)
        ).is_success
    run = api.post("executions", json=dict(agent_id=id, objective="read document")).json()
    result = until(api, run["id"], "failed")
    assert result["tokens"] == 42 and result["tool_calls"] == 0
    assert [s["name"] for s in calls[0]["sources"]] == ["allowed"]
    assert api.get("audit-logs").json()[0]["operation"] == "tool"
    team = api.post("teams", json=dict(name="Bounded", agent_ids=[id], max_tokens=1)).json()
    rid = api.post("executions", json=dict(team_id=team["id"], objective="read document")).json()[
        "id"
    ]
    assert until(api, rid, "failed")["calls"] == 0
    assert len(calls) == 1


def test_rerun_and_bundle(api):
    import json
    import io
    import zipfile
    from app.store import root

    w = api.post("seed", json={}).json()
    data = {"workflow_id": w["id"], "objective": "Original input"}
    rid = api.post("executions", json=data).json()["id"]
    until(api, rid, "waiting")
    export = f"executions/{rid}/bundle"
    assert api.get(export).status_code == 409
    pending = api.get("approvals").json()[0]
    assert api.post("approvals/" + pending["id"] + "/approve", json={}).is_success
    first = until(api, rid)
    assert api.get(export, headers={"X-Workspace": "outsider"}).status_code == 404
    with zipfile.ZipFile(io.BytesIO(api.get(export).content)) as bundle:
        assert json.loads(bundle.read("execution.json"))["id"] == rid
        assert (
            json.loads(bundle.read("events.jsonl").splitlines()[-1])["type"]
            == "execution.completed"
        )
        artifact = json.loads(bundle.read("manifest.json"))[0]
        assert bundle.read(artifact["filename"]).decode() == first["result"]
    data["objective"] = "Revised input"
    path = f"executions?rerun_of={rid}"
    assert api.post(path, json=data).status_code == 409
    rev = api.post("plans", json=data).json()["revision"]
    assert api.patch("workflows/" + w["id"], json={"description": "Changed"}).is_success
    assert api.post(path + "&revision=" + rev, json=data).status_code == 409
    rev = api.post("plans", json=data).json()["revision"]
    child = api.post(path + "&revision=" + rev, json=data).json()
    assert child["rerun_of"] == rid
    until(api, child["id"], "waiting")
    assert api.get("approvals").json()[0]["id"] != pending["id"]
    assert api.get("executions/" + rid).json() == first
    (root / artifact["path"]).write_bytes(b"unexpected")
    assert api.get(export).status_code == 409

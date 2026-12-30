import asyncio
import hashlib
from tempfile import SpooledTemporaryFile
from zipfile import ZipFile, ZIP_DEFLATED
from starlette.background import BackgroundTask
from .store import engine, records
import json
import time
from typing import Literal, Annotated
from fastapi import APIRouter, Depends, Request, HTTPException, Query
from fastapi.responses import FileResponse, StreamingResponse
from .access import db
from .store import Store, root
from .models import Run
from .planning import plan
from .runtime import control, start, Execution, jobs, terminal

router = APIRouter()
DB = Annotated[Store, Depends(db)]


def revision(spec: dict) -> str:
    return hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()


@router.post("/plans")
async def preview(data: Run, store: DB):
    spec = plan(store, data)
    return {**spec, "revision": revision(spec)}


@router.post("/executions")
async def launch(data: Run, store: DB, request: Request):
    key = request.headers.get("idempotency-key")
    if key:
        for run in store.list("executions", 500):
            if run.get("dedupe") == key:
                if run["request"] != data.model_dump():
                    raise HTTPException(409, "Key already used")
                return run
    parent = request.query_params.get("rerun_of")
    if parent:
        previous = store.get("executions", parent)
        if previous["status"] not in terminal:
            raise HTTPException(409, "Wait for the original run to finish")
        for field in ("workflow_id", "team_id", "agent_id"):
            if previous["request"][field] != getattr(data, field):
                raise HTTPException(422, "Reruns must use the same target")
    expected = request.query_params.get("revision")
    if parent and not expected:
        raise HTTPException(409, "Preview the current configuration before rerunning")
    if expected and expected != revision(plan(store, data)):
        raise HTTPException(409, "The configuration changed. Preview the plan again.")
    return start(store, data, dedupe=key, rerun_of=parent)


@router.post("/agents/{id}/test")
@router.post("/workflows/{id}/execute")
async def test(id: str, data: dict, store: DB, request: Request):
    field = "agent_id" if request.url.path.endswith("/test") else "workflow_id"
    return start(store, Run(objective=data.get("objective"), **{field: id}))


@router.post("/executions/{id}/{action}")
async def manage(id: str, action: Literal["pause", "resume", "cancel"], store: DB):
    return control(store, id, action)


@router.post("/emergency-stop")
async def stop(store: DB):
    ids = [r["id"] for r in store.list("executions", 10000) if r["status"] not in terminal]
    for id in ids:
        control(store, id, "cancel")
    return ids


@router.get("/executions/{id}/events")
async def events(id: str, store: DB, offset: int = Query(0, ge=0)):
    store.get("executions", id)
    return store.list("events/" + id, 1000, offset, True)


@router.get("/executions/{id}/stream")
async def stream(id: str, store: DB, request: Request, offset: int = Query(0, ge=0)):
    store.get("executions", id)

    async def feed():
        cursor = max(offset, int(request.headers.get("last-event-id", "0")))
        tick = 0
        while not await request.is_disconnected():
            items = store.list("events/" + id, 50, cursor, True)
            for event in items:
                cursor += 1
                yield f"id: {cursor}\ndata: {json.dumps(event)}\n\n"
            if not items and store.get("executions", id)["status"] in terminal:
                return
            if tick % 40 == 0:
                yield ": heartbeat\n\n"
            tick += 1
            if len(items) < 50:
                await asyncio.sleep(0.3)

    return StreamingResponse(
        feed(), media_type="text/event-stream", headers={"X-Accel-Buffering": "no"}
    )


@router.get("/tasks")
async def tasks(store: DB):
    return [
        dict(**t, **{"state": r["states"][t["key"]], "execution_id": r["id"]})
        for r in store.list("executions")
        for t in r["plan"]["tasks"]
    ]


@router.post("/approvals/{id}/{decision}")
async def approve(id: str, decision: Literal["approve", "reject"], store: DB, request: Request):
    if await request.body() not in (b"", b"{}", b"null"):
        raise HTTPException(400, "Approval parameters cannot be edited")
    row = store.get("approvals", id)
    rid = row["execution_id"]
    job = Execution(store, store.get("executions", rid))
    if (
        row["status"] != "pending"
        or job.run["status"] != "waiting"
        or rid in jobs
        or time.time() >= row["expires"]
    ):
        raise HTTPException(409, "Request is not actionable")
    row["status"] = "approved" if decision == "approve" else "rejected"
    store.save("approvals", row)
    job.record(
        "audit-logs",
        "approval.resolved",
        row["task"],
        operation=decision,
        approval_id=id,
        role=request.state.role,
    )
    if decision == "reject":
        job.finish("cancelled", "Rejected")
    elif not any(a["status"] == "pending" for a in store.for_run("approvals", rid)):
        job.launch()
    return row


@router.get("/executions/{id}/approvals")
async def pending_for_run(id: str, store: DB):
    run = store.get("executions", id)
    if run["status"] != "waiting":
        return []
    now = time.time()
    return [
        row
        for row in store.for_run("approvals", id)
        if row["status"] == "pending" and row["expires"] > now
    ]


@router.get("/executions/{id}/artifacts")
async def outputs(id: str, store: DB):
    store.get("executions", id)
    return store.for_run("artifacts", id)


@router.get("/artifacts/{id}/download")
async def download(id: str, store: DB):
    artifact = store.get("artifacts", id)
    return FileResponse(
        root / artifact["path"],
        filename=artifact["name"],
        media_type="application/octet-stream",
        headers={"X-Content-Type-Options": "nosniff"},
    )


@router.delete("/artifacts/{id}")
async def remove_artifact(id: str, store: DB):
    (root / store.get("artifacts", id)["path"]).unlink(missing_ok=True)
    store.remove("artifacts", id)
    return {"deleted": id}


@router.get("/executions/{id}/bundle")
def bundle(id: str, store: DB):
    run = store.get("executions", id)
    if run["status"] not in terminal:
        raise HTTPException(409, "Wait until execution finishes before exporting")
    file = SpooledTemporaryFile(max_size=4 * 1024 * 1024, mode="w+b")
    try:
        with ZipFile(file, "w", compression=ZIP_DEFLATED) as archive:
            archive.writestr("execution.json", json.dumps(run, indent=2))
            with archive.open("events.jsonl", "w") as log, engine.connect() as db:
                query = store.query("events/" + id).order_by(records.c.sequence)
                for event in db.scalars(query.execution_options(yield_per=50)):
                    log.write((json.dumps(event) + "\n").encode())
            with engine.connect() as db:
                query = store.query("artifacts").where(
                    records.c.data["execution_id"].as_string() == id
                )
                artifacts = list(db.scalars(query))
            for artifact in artifacts:
                try:
                    content = (root / artifact["path"]).read_bytes()
                except FileNotFoundError:
                    raise HTTPException(409, "Artifact file is missing") from None
                if hashlib.sha256(content).hexdigest() != artifact["sha256"]:
                    raise HTTPException(409, "Artifact integrity check failed")
                artifact["filename"] = "artifacts/" + artifact["id"] + ".md"
                archive.writestr(artifact["filename"], content)
            archive.writestr("manifest.json", json.dumps(artifacts, indent=2))
        file.seek(0)
        return StreamingResponse(
            iter(lambda: file.read(65536), b""),
            media_type="application/zip",
            headers={"Content-Disposition": f'attachment; filename="swarmx-{id}.zip"'},
            background=BackgroundTask(file.close),
        )
    except Exception:
        file.close()
        raise


@router.get("/approval-inbox")
def inbox(store: DB, limit: int = Query(10, ge=1, le=50), offset: int = Query(0, ge=0)):
    """List actionable requests without including sensitive task parameters."""
    from sqlalchemy import select, func, and_

    runs = records.alias("runs")
    approval = records.c.data
    deadline = approval["expires"].as_float()
    query = (
        select(
            records.c.id,
            approval["execution_id"].as_string().label("execution_id"),
            approval["action"].as_string().label("action"),
            approval["task"].as_string().label("task"),
            deadline.label("expires"),
            runs.c.data["plan"]["name"].as_string().label("name"),
        )
        .select_from(
            records.join(
                runs,
                and_(
                    runs.c.workspace == records.c.workspace,
                    runs.c.kind == "executions",
                    runs.c.id == approval["execution_id"].as_string(),
                ),
            )
        )
        .where(
            records.c.workspace == store.workspace,
            records.c.kind == "approvals",
            approval["status"].as_string() == "pending",
            deadline > time.time(),
            runs.c.data["status"].as_string() == "waiting",
        )
    )
    with engine.connect() as db:
        total = db.scalar(select(func.count()).select_from(query.subquery()))
        rows = db.execute(query.order_by(deadline, records.c.sequence).limit(limit).offset(offset))
        return {"total": total, "items": [dict(row) for row in rows.mappings()]}

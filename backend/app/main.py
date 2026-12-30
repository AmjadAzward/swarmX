import asyncio
import platform
import shutil
import subprocess
from contextlib import asynccontextmanager
from fastapi import FastAPI, APIRouter, HTTPException, Request, Query
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError
import psutil
from . import providers, tools, templates, executions, lab, scheduler, access
from .executions import DB
from .store import schema, engine
from .runtime import jobs
from .models import definitions, Strict, Name
from .planning import validate


@asynccontextmanager
async def lifespan(app):
    schema.create_all(engine)
    task = asyncio.create_task(scheduler.loop())
    yield
    tasks = [task, *(j[1] for j in jobs.values())]
    for t in tasks:
        t.cancel()
    await asyncio.gather(*tasks, return_exceptions=True)


app = FastAPI(title="SwarmX", version="0.1.0", lifespan=lifespan)
app.middleware("http")(access.access)
app.add_middleware(
    CORSMiddleware,
    allow_origins=access.ORIGINS,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=[
        "Authorization",
        "Content-Type",
        "X-Workspace",
        "Idempotency-Key",
        "Last-Event-ID",
    ],
)
api = APIRouter()
api.include_router(executions.router)
api.include_router(lab.router)


@app.exception_handler(ValueError)
@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    if isinstance(exc, (ValidationError, RequestValidationError)):
        detail = " · ".join(".".join(map(str, e["loc"])) + " " + e["msg"] for e in exc.errors()[:4])
    else:
        detail = str(exc)
    return JSONResponse({"detail": detail}, 422)


@api.get("/health")
async def health(store: DB, request: Request):
    return dict(
        status="online",
        workspace=store.workspace,
        role=request.state.role,
        authenticated=bool(access.KEYS),
    )


@api.get("/system")
async def system():
    import os
    from importlib.util import find_spec
    from . import sandbox

    node = None
    if shutil.which("node"):
        try:
            node = (
                await asyncio.to_thread(
                    subprocess.check_output, ["node", "-v"], text=True, timeout=3
                )
            ).strip()
        except (OSError, subprocess.SubprocessError):
            pass
    try:
        ollama = await providers.models("ollama")
    except Exception:
        ollama = None
    return dict(
        os=platform.system(),
        architecture=platform.machine(),
        available_ram=psutil.virtual_memory().available,
        python=platform.python_version(),
        node=node,
        database=engine.dialect.name,
        crewai=find_spec("crewai") is not None,
        broker_configured=bool(os.getenv("SWARM_REDIS")),
        sandbox_configured=bool(sandbox.image()),
        concurrency=int(os.getenv("SWARM_WORKERS", "3")),
        ollama=ollama,
    )


@api.get("/stats")
async def stats(store: DB):
    from sqlalchemy import func, select
    from .store import records

    with engine.connect() as conn:
        return dict(
            conn.execute(
                select(records.c.kind, func.count())
                .where(records.c.workspace == store.workspace, ~records.c.kind.contains("/"))
                .group_by(records.c.kind)
            ).all()
        )


@api.get("/dashboard")
def dashboard(store: DB, workflow_id: str = Query("", max_length=32)):
    from sqlalchemy import select, func
    from .store import records

    table = records.c
    data = table.data
    workspace = table.workspace == store.workspace
    with engine.connect() as db:
        counts = dict(
            db.execute(
                select(table.kind, func.count())
                .where(workspace, table.kind.in_(["agents", "teams", "executions", "workflows"]))
                .group_by(table.kind)
            ).all()
        )
        choices = db.execute(
            select(table.id, data["name"].as_string().label("name"))
            .where(workspace, table.kind == "workflows", data["archived"].as_boolean().is_(False))
            .order_by(table.sequence.desc())
        )
        workflows = [dict(row) for row in choices.mappings()]
        recent = db.execute(
            select(
                table.id,
                data["created"].as_float().label("created"),
                data["status"].as_string().label("status"),
                data["plan"]["name"].as_string().label("name"),
            )
            .where(workspace, table.kind == "executions")
            .order_by(table.sequence.desc())
            .limit(5)
        )
        runs = [dict(row) for row in recent.mappings()]
        current = None
        agents = []
        if workflows:
            selected = next((item for item in workflows if item["id"] == workflow_id), workflows[0])
            current = db.scalar(store.query("workflows").where(table.id == selected["id"]))
            if current:
                ids = {task["agent_id"] for task in current["tasks"]}
                members = db.execute(
                    select(
                        table.id,
                        data["name"].as_string().label("name"),
                        data["model"].as_string().label("model"),
                        data["approval"].as_boolean().label("approval"),
                    ).where(workspace, table.kind == "agents", table.id.in_(ids))
                )
                agents = [dict(row) for row in members.mappings()]
    return dict(counts=counts, workflows=workflows, current=current, agents=agents, recent=runs)


@api.get("/providers")
async def provider_list():
    return [
        dict(
            name=k,
            configured=providers.available(k),
            prices={m: p for m, p in providers.PRICES.items() if m.startswith(k + "/")},
        )
        for k in providers.BASES
    ]


@api.get("/providers/{id}/models")
@api.post("/providers/{id}/test")
async def discover(id: str):
    try:
        return await providers.models(id)
    except Exception:
        raise HTTPException(
            502, "Model discovery unavailable. Check configuration and service."
        ) from None


@api.get("/tools")
async def registry():
    return list(tools.registry().values())


@api.get("/tools/{name}")
async def detail(name: str):
    if name not in tools.registry():
        raise HTTPException(404)
    return tools.registry()[name]


@api.get("/mcp/servers")
async def servers():
    return [
        dict(name=k, enabled=v.get("enabled", False), tools=v["tools"], transport="streamable-http")
        for k, v in tools.SERVERS.items()
    ]


@api.post("/mcp/servers/{name}/connect")
async def inspect(name: str):
    try:
        return await tools.remote(name)
    except Exception:
        raise HTTPException(502, "MCP discovery failed") from None


class Pack(Strict):
    name: Name
    provider: Name
    model: Name


@api.get("/templates")
async def packs():
    return templates.PACKS


@api.post("/templates")
async def install(data: Pack, store: DB):
    return templates.install(store, **data.model_dump())


@api.post("/seed")
async def demo(store: DB):
    return templates.seed(store)


@api.post("/memory/search")
async def search(data: dict, store: DB):
    return [
        m
        for m in store.list("memory", 500)
        if str(data.get("query", "")).casefold() in m["content"].casefold()
    ]


@api.post("/workflows/{id}/validate")
async def check(id: str, store: DB):
    validate(store, "workflows", store.get("workflows", id))
    return {"valid": True}


def routes(kind):
    path = "/" + kind

    @api.get(path, name="list_" + kind)
    async def listing(
        store: DB, limit: int = Query(100, ge=1, le=500), offset: int = Query(0, ge=0), q: str = ""
    ):
        items = store.list(kind, limit, offset)
        return [x for x in items if q.casefold() in str(x).casefold()] if q else items

    @api.get(path + "/{id}", name="get_" + kind)
    async def get(id: str, store: DB):
        return store.get(kind, id)

    if kind not in definitions:
        return
    model = definitions[kind]

    @api.post(path, name="create_" + kind)
    async def create(data: model, store: DB):
        body = data.model_dump()
        validate(store, kind, body)
        return store.add(kind, body)

    @api.patch(path + "/{id}", name="edit_" + kind)
    async def update(id: str, data: dict, store: DB):
        item = store.get(kind, id)
        if data.pop("version", item["version"]) != item["version"]:
            raise HTTPException(409, "Version changed")
        body = model.model_validate(
            {**{k: item[k] for k in model.model_fields if k in item}, **data}
        ).model_dump()
        validate(store, kind, body)
        return store.save(kind, {**item, **body}, True)

    @api.get(path + "/{id}/versions", name="history_" + kind)
    async def history(id: str, store: DB):
        return [store.get(kind, id), *store.list("history/" + kind + "/" + id)]

    @api.delete(path + "/{id}", name="delete_" + kind)
    async def remove(id: str, store: DB):
        store.get(kind, id)
        store.remove(kind, id)
        return {"deleted": id}


for name in [
    *definitions,
    "executions",
    "approvals",
    "blackboard",
    "messages",
    "artifacts",
    "evaluations",
    "benchmarks",
    "usage",
    "audit-logs",
]:
    routes(name)
app.include_router(api, prefix="/api/v1")

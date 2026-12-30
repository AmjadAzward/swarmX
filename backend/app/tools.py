from . import sandbox, connectors
import asyncio
import csv
import io
import json
import os
import re
import statistics
from collections import Counter
from datetime import datetime, timezone
import httpx
from jsonschema import Draft202012Validator
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from .models import validate_schema

SERVERS = json.loads(os.getenv("SWARM_MCP", "{}"))
DENIED = set(os.getenv("SWARM_DENY", "").split(","))


def metrics(text):
    words = re.findall(r"[\w'-]+", text.lower())
    return {
        "words": len(words),
        "unique": len(set(words)),
        "characters": len(text),
        "lines": len(text.splitlines()),
    }


def keywords(text):
    return dict(
        Counter(w for w in re.findall(r"\w+", text.casefold()) if len(w) > 3).most_common(12)
    )


def stats(text):
    nums = [float(i) for i in re.split(r"[\s,]+", text.strip())]
    return dict(
        count=len(nums),
        sum=sum(nums),
        min=min(nums),
        max=max(nums),
        mean=statistics.mean(nums),
        median=statistics.median(nums),
    )


def report(text):
    return "# Analysis report\n\n" + "\n\n".join(
        f"## Result {i + 1}\n\n{part}" for i, part in enumerate(text.split("\n---\n"))
    )


HANDLERS = {
    "text.metrics": metrics,
    "text.keywords": keywords,
    "numbers.statistics": stats,
    "json.format": json.loads,
    "csv.records": lambda s: list(csv.DictReader(io.StringIO(s))),
    "markdown.report": report,
    "text.uppercase": str.upper,
    "time.utc": lambda _: datetime.now(timezone.utc).isoformat(),
    "calculator": lambda s: calculate(json.loads(s)),
}


def calculate(data):
    a, b = data["a"], data["b"]
    if type(a) not in (int, float) or type(b) not in (int, float):
        raise ValueError("Numbers required")
    return {"+": lambda: a + b, "-": lambda: a - b, "*": lambda: a * b, "/": lambda: a / b}[
        data["op"]
    ]()


INPUT = {
    "type": "object",
    "properties": {"text": {"type": "string", "maxLength": 64000}},
    "required": ["text"],
    "additionalProperties": False,
}


def registry():
    items = {
        k: {"name": k, "schema": INPUT, "approval": False, "effect": "local computation"}
        for k in HANDLERS
    }
    items.update(connectors.registry())
    if sandbox.image():
        items["sandbox.python"] = dict(
            name="sandbox.python",
            schema=INPUT,
            approval=True,
            effect="Execute Python in isolated container " + sandbox.image(),
        )
    for server, config in SERVERS.items():
        if config.get("enabled", False):
            for tool in config["tools"]:
                name = f"mcp.{server}.{tool}"
                items[name] = dict(
                    name=name,
                    approval=True,
                    effect="External call to " + server + " · may modify remote data",
                )
    return {k: v for k, v in items.items() if k not in DENIED}


async def remote(server: str, tool: str | None = None, args: dict | None = None):
    cfg = SERVERS.get(server)
    if not cfg or not cfg.get("enabled") or (tool and tool not in cfg["tools"]):
        raise PermissionError("Server or tool disabled")
    headers = {}
    token = os.getenv("MCP_" + server.upper() + "_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    async with (
        asyncio.timeout(25),
        httpx.AsyncClient(headers=headers, trust_env=False, follow_redirects=False) as http,
        streamable_http_client(cfg["url"], http_client=http) as (read, write, _),
        ClientSession(read, write) as session,
    ):
        caps = (await session.initialize()).capabilities
        tools = (await session.list_tools()).tools if caps.tools else []
        if tool:
            item = next(t for t in tools if t.name == tool)
            validate_schema(item.inputSchema)
            Draft202012Validator(item.inputSchema).validate(args)
            result = await session.call_tool(tool, args)
            if result.isError:
                raise ValueError("MCP returned an error")
            return result.model_dump(mode="json", exclude_none=True)
        return dict(
            tools=[t.model_dump(mode="json") for t in tools if t.name in cfg["tools"]],
            resources=[r.name for r in (await session.list_resources()).resources]
            if caps.resources
            else [],
            prompts=[p.name for p in (await session.list_prompts()).prompts]
            if caps.prompts
            else [],
        )


def authorize(agent, plan, name):
    if name not in registry() or name not in agent["tools"] or name not in plan["tools"]:
        raise PermissionError("Tool denied by policy")
    return registry()[name]


async def execute(name, args):
    if name not in registry():
        raise PermissionError("Unknown tool")
    if name.startswith("connector."):
        value = await connectors.execute(name, args)
    elif name.startswith("mcp."):
        _, server, tool = name.split(".", 2)
        value = await remote(server, tool, args)
    else:
        Draft202012Validator(INPUT).validate(args)
        value = (
            await sandbox.run(args["text"])
            if name == "sandbox.python"
            else HANDLERS[name](args["text"])
        )
    text = (
        value
        if isinstance(value, str)
        else json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2)
    )
    if len(text) > 64000:
        raise ValueError("Tool output too large")
    return text

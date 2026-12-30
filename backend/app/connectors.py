"""Only operators set endpoints. Agents can never supply URLs, headers or credentials."""

import hashlib
import json
import os
import re
import time
from urllib.parse import urlsplit
import httpx
from jsonschema import Draft202012Validator

HOSTS = {
    "github": "api.github.com",
    "gitlab": "gitlab.com",
    "drive": "www.googleapis.com",
    "gmail": "gmail.googleapis.com",
    "slack": "slack.com",
    "teams": "graph.microsoft.com",
    "notion": "api.notion.com",
    "trello": "api.trello.com",
}
EMPTY = {"type": "object", "additionalProperties": False}
WEBHOOK = {
    "type": "object",
    "properties": {"text": {"type": "string", "maxLength": 8000}},
    "required": ["text"],
    "additionalProperties": False,
}
connections = json.loads(os.getenv("SWARM_CONNECTORS", "{}"))
last = {}


def spec(key):
    cfg = connections[key]
    kind = cfg["service"]
    if not re.fullmatch("[a-z][a-z0-9_]{0,39}", key):
        raise ValueError("Invalid connector ID")
    parsed = urlsplit(cfg["url"])
    if (
        parsed.scheme != "https"
        or parsed.username
        or parsed.password
        or not parsed.hostname
        or parsed.fragment
        or parsed.port not in (None, 443)
    ):
        raise ValueError("Use a fixed HTTPS endpoint")
    if kind == "jira":
        if not parsed.hostname.endswith(".atlassian.net"):
            raise ValueError("Expected Jira Cloud host")
    elif kind not in ("rest", "webhook") and HOSTS.get(kind) != parsed.hostname:
        raise ValueError("Unexpected service domain")
    write = kind == "webhook"
    return dict(
        name="connector." + key,
        service=kind,
        target=parsed.hostname,
        schema=WEBHOOK if write else EMPTY,
        approval=True,
        version=hashlib.sha256(json.dumps(cfg, sort_keys=True).encode()).hexdigest(),
        effect=("POST supplied text to " if write else "GET configured resource from ")
        + parsed.hostname
        + " · "
        + cfg["description"],
    )


def registry():
    return {"connector." + k: spec(k) for k, v in connections.items() if v.get("enabled") is True}


async def execute(name, args):
    item = registry()[name]
    key = name.split(".")[1]
    cfg = connections[key]
    Draft202012Validator(item["schema"]).validate(args)
    if time.monotonic() - last.get(key, float("-inf")) < max(1, cfg.get("interval", 5)):
        raise ValueError("Connector rate limit")
    headers = {"Accept": "application/json"}
    token = os.getenv("SWARM_CONNECTOR_" + key.upper() + "_TOKEN")
    if cfg.get("auth", True):
        if not token:
            raise PermissionError("Missing connector token")
        headers["Authorization"] = "Bearer " + token
    if item["service"] == "notion":
        headers["Notion-Version"] = cfg["version"]
    write = item["service"] == "webhook"
    last[key] = time.monotonic()
    async with httpx.AsyncClient(timeout=12, trust_env=False, follow_redirects=False) as client:
        async with client.stream(
            "POST" if write else "GET", cfg["url"], headers=headers, json=args if write else None
        ) as r:
            if not r.is_success:
                raise ValueError(f"Connector returned HTTP {r.status_code}")
            output = bytearray()
            async for chunk in r.aiter_bytes(chunk_size=8192):
                output.extend(chunk)
                if len(output) > 60000:
                    raise ValueError("Connector response too large")
            text = output.decode("utf-8")
            if token:
                text = text.replace(token, "[redacted]")
            return text or f"HTTP {r.status_code}"

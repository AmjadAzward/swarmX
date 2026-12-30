from collections import defaultdict, deque
import json
import os
import time
import secrets
import re
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from .store import Store, uid

KEYS = json.loads(os.getenv("SWARM_KEYS", "{}"))
ORIGINS = os.getenv(
    "SWARM_ORIGINS",
    "http://127.0.0.1:3000,http://localhost:3000,http://127.0.0.1:8000,http://localhost:8000",
).split(",")
windows = defaultdict(deque)


def authorize(request):
    host = request.url.hostname
    origin = request.headers.get("origin")
    if origin and origin not in ORIGINS:
        raise HTTPException(403, "Origin rejected")
    if not KEYS:
        if (
            host not in {"localhost", "127.0.0.1", "::1", "testserver"}
            or request.client is None
            or request.client.host not in {"127.0.0.1", "::1", "testclient"}
        ):
            raise HTTPException(401, "Loopback only")
        return {"role": "owner", "workspace": request.headers.get("x-workspace", "local")}
    token = request.headers.get("authorization", "").removeprefix("Bearer ")
    for key, identity in KEYS.items():
        if len(key) >= 24 and secrets.compare_digest(key.encode(), token.encode()):
            return identity
    raise HTTPException(401, "API key required")


async def access(request: Request, call_next):
    rid = uid()
    try:
        user = authorize(request)
        space = user["workspace"]
        if not re.fullmatch("[a-zA-Z0-9_-]{1,48}", space):
            raise HTTPException(400, "Invalid workspace")
        role = user["role"]
        method = request.method
        if role not in ("viewer", "reviewer", "operator", "developer", "owner"):
            raise HTTPException(403)
        if method not in ("GET", "HEAD"):
            path = request.url.path
            allowed = {
                "reviewer": r"approvals/[a-f0-9]+/(approve|reject)",
                "operator": r"executions(/[a-f0-9]+/(pause|resume|cancel))?",
                "developer": r"(agents|teams|workflows|prompts|memory|knowledge)(/[a-f0-9]+)?|plans",
            }
            if role != "owner" and not re.fullmatch(
                "/api/v1/(" + allowed.get(role, "(?!)") + ")", path
            ):
                raise HTTPException(403, "Insufficient role")
            if (
                method != "DELETE"
                and request.headers.get("content-type", "").split(";")[0] != "application/json"
            ):
                raise HTTPException(415, "JSON required")
            if len(await request.body()) > 512000:
                raise HTTPException(413, "Payload too large")
        q = windows[(space, role)]
        now = time.monotonic()
        while q and q[0] < now - 60:
            q.popleft()
        if len(q) >= 600:
            raise HTTPException(429, "Rate limit reached")
        q.append(now)
        request.state.store = Store(space)
        request.state.role = role
        response = await call_next(request)
    except HTTPException as exc:
        response = JSONResponse({"detail": exc.detail}, status_code=exc.status_code)
    response.headers["X-Request-ID"] = rid
    response.headers["Cache-Control"] = "no-store"
    return response


def db(request: Request) -> Store:
    return request.state.store

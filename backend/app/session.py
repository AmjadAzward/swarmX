import os
import time
import json
import asyncio
import httpx
from jsonschema import Draft202012Validator
from . import providers, tools
from .context import assemble


class Waiting(Exception):
    pass


class Halt(Exception):
    pass


class Session:
    def __init__(self, store, run):
        self.store = store
        self.run = run
        self.plan = run["plan"]
        self.id = run["id"]

    def save(self):
        self.store.save("executions", self.run)

    def event(self, kind, key="", **fields):
        row = self.store.add(
            "events/" + self.id, dict(type=kind, task=key, execution_id=self.id, **fields)
        )
        return row

    def record(self, kind, event, key, **fields):
        row = self.store.add(kind, dict(task=key, execution_id=self.id, **fields))
        self.event(event, key, record=row)
        return row

    def check(self):
        if self.run["status"] != "running":
            raise Halt()
        if time.time() > self.run["deadline"]:
            raise ValueError("Execution expired")

    def gate(self, key, action, params):
        self.check()
        for row in self.store.for_run("approvals", self.id):
            if (
                row["execution_id"] != self.id
                or row["task"] != key
                or row["action"] != action
                or row["params"] != params
            ):
                continue
            if row["expires"] <= time.time():
                raise ValueError("Approval expired")
            if row["status"] == "approved":
                row["status"] = "used"
                self.store.save("approvals", row)
                return
            if row["status"] == "pending":
                raise Waiting()
        self.record(
            "approvals",
            "approval.requested",
            key,
            status="pending",
            action=action,
            params=params,
            expires=self.run["deadline"],
            cost_limit=self.plan["max_cost"],
        )
        raise Waiting()

    async def tool(self, agent, key, state):
        call = state["pending"]
        name, args = call["tool"], call["args"]
        self.check()
        try:
            spec = tools.authorize(agent, self.plan, name)
        except PermissionError:
            self.record("audit-logs", "policy.denied", key, operation="tool", agent=agent["id"])
            raise
        if self.run["tool_calls"] >= self.plan["max_tools"]:
            raise ValueError("Tool budget exceeded")
        if spec["approval"]:
            server = name.split(".")[1] if name.startswith("mcp.") else name
            self.gate(
                key,
                "external tool",
                dict(
                    agent=agent["name"],
                    effect=spec["effect"],
                    target=server,
                    configuration=spec.get("version"),
                    call=call,
                ),
            )
        self.run["tool_calls"] += 1
        self.record(
            "audit-logs", "tool.requested", key, operation=name, agent=agent["id"], args=args
        )
        state["inflight"] = True
        self.save()
        if os.getenv("SWARM_REDIS") and name in tools.HANDLERS:
            from .worker import dispatch

            self.event("worker.queued", key, operation="builtin")
            output = await dispatch(
                "builtin", [name, args], min(self.run["deadline"], time.time() + agent["timeout"])
            )
        else:
            output = await tools.execute(name, args)
        state["tools"].append({"tool": name, "result": output})
        del state["pending"]
        state.pop("inflight")
        self.event("tool.completed", key, name=name, result=output)
        self.save()
        return output

    async def model(self, agent, key, task, state):
        system, data, estimate, cut = assemble(self.store, self.run, agent, task, state)
        reserve = estimate + agent["max_tokens"]
        cost = providers.price(agent, estimate, agent["max_tokens"])
        for retry in range(agent["retries"] + 1):
            self.check()
            if (
                self.run["calls"] >= self.plan["max_calls"]
                or self.run["tokens"] + reserve > self.plan["max_tokens"]
            ):
                raise ValueError("Model or token budget exceeded")
            cap = self.plan["max_cost"]
            if cap is not None and (cost is None or self.run["cost"] + cost > cap):
                raise ValueError("Missing price or cost limit exceeded")
            self.run["calls"] += 1
            self.run["tokens"] += reserve
            self.run["cost"] += cost or 0
            self.event(
                "model.requested",
                key,
                provider=agent["provider"],
                model=agent["model"],
                reserved_tokens=reserve,
                truncated=cut,
            )
            self.save()
            try:
                if os.getenv("SWARM_REDIS") and agent["provider"] != "apple":
                    from .worker import dispatch

                    self.event("worker.queued", key, operation="model")
                    config = {
                        k: agent[k] for k in ("model", "provider", "temperature", "max_tokens")
                    }
                    text, usage = await dispatch(
                        "model",
                        [config, system, data],
                        min(self.run["deadline"], time.time() + agent["timeout"]),
                    )
                else:
                    text, usage = await providers.invoke(agent, system, data)
                break
            except httpx.HTTPError as exc:
                if retry >= agent["retries"] or (
                    isinstance(exc, httpx.HTTPStatusError)
                    and exc.response.status_code not in [429, 500, 502, 503, 504]
                ):
                    raise
                self.event("model.retry", key)
                await asyncio.sleep(2**retry)
        if usage["input"] is not None and usage["output"] is not None:
            self.run["tokens"] += usage["input"] + usage["output"] - reserve
        if usage["estimated_usd"] is not None:
            self.run["cost"] += usage["estimated_usd"] - (cost or 0)
        self.record("usage", "usage.updated", key, agent=agent["id"], **usage)
        self.save()
        if not isinstance(text, str) or not text.strip() or len(text) > 64000:
            raise ValueError("Invalid response")
        return text

    async def invoke(self, task, state, agent):
        key = task["key"]
        if agent["provider"] == "local":
            content = (
                "\n---\n".join(self.run["states"][i]["output"] for i in task["dependencies"])
                or self.run["objective"]
            )
            state["pending"] = {"tool": agent["model"], "args": {"text": content}}
            output = await self.tool(agent, key, state)
        else:
            while True:
                if "pending" in state:
                    await self.tool(agent, key, state)
                if state["iterations"] >= agent["iterations"]:
                    raise ValueError("Iteration limit reached")
                state["iterations"] += 1
                output = await self.model(agent, key, task, state)
                try:
                    request = json.loads(output)
                except ValueError:
                    break
                if not isinstance(request, dict) or "tool" not in request:
                    break
                if (
                    set(request) != {"tool", "args"}
                    or not isinstance(request["tool"], str)
                    or not isinstance(request["args"], dict)
                ):
                    raise ValueError("Malformed tool request")
                if state["iterations"] >= agent["iterations"]:
                    raise ValueError("No remaining iteration for tool result")
                state["pending"] = request
        if agent["output_schema"] is not None:
            Draft202012Validator(agent["output_schema"]).validate(json.loads(output))
        return output

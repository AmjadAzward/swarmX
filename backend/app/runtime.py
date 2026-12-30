import asyncio
import hashlib
import time
import os
import httpx
from typing import TypedDict
from langgraph.graph import START, END, StateGraph
from .planning import plan
from .session import Session, Waiting, Halt
from .store import root, uid, Store

jobs = {}
workers = asyncio.Semaphore(int(os.getenv("SWARM_WORKERS", "3")))
terminal = {"completed", "failed", "cancelled"}


class GraphState(TypedDict):
    remaining: int
    route: str


def describe(exc):
    if (
        isinstance(exc, (PermissionError, ValueError))
        and type(exc) in (PermissionError, ValueError)
        and len(str(exc)) < 100
    ):
        return str(exc)
    if isinstance(exc, httpx.HTTPStatusError):
        return f"Provider HTTP {exc.response.status_code}"
    if isinstance(exc, TimeoutError):
        return "Time limit exceeded"
    return type(exc).__name__ + " · check the configuration and inputs"


class Execution(Session):
    def finish(self, status, error=None):
        self.run.update(status=status, error=error, finished=time.time())
        for state in self.run["states"].values():
            if state["status"] not in ("completed", "failed", "skipped"):
                state["status"] = "cancelled"
        for row in self.store.for_run("approvals", self.id):
            if row["execution_id"] == self.id and row["status"] in ("pending", "approved"):
                row["status"] = "expired"
                self.store.save("approvals", row)
        self.event("execution." + status, error=error)
        self.save()

    async def step(self, t):
        key = t["key"]
        state = self.run["states"][key]
        agent = self.run["agents"][t["agent_id"]]
        try:
            self.check()
            if not state.get("started"):
                if t["contains"] and not any(
                    t["contains"] in self.run["states"][dep]["output"] for dep in t["dependencies"]
                ):
                    state.update(status="skipped", output="")
                    self.event("task.skipped", key)
                    return
                if t["approval"] or agent["approval"]:
                    self.gate(
                        key, "run task", dict(agent=agent, task=t, objective=self.run["objective"])
                    )
                for dep in t["dependencies"]:
                    previous = self.run["states"][dep]
                    self.record(
                        "messages",
                        "message.sent",
                        key,
                        sender=previous["agent_id"],
                        recipient=agent["id"],
                        channel=self.id,
                        type="task result",
                        payload=previous["output"],
                        correlation=dep,
                    )
                state["started"] = time.time()
            state["status"] = "running"
            self.event("agent.started", key, agent=agent["name"])
            self.save()
            async with asyncio.timeout(agent["timeout"]):
                output = await self.invoke(t, state, agent)
            state.update(status="completed", output=output, finished=time.time())
            self.record(
                "blackboard",
                "task.completed",
                key,
                author=agent["id"],
                content=output,
                verified=False,
                sources=t["dependencies"],
            )
            self.save()
        except Waiting:
            state["status"] = "waiting"
        except Halt:
            pass
        except Exception as exc:
            state.update(status="failed", error=describe(exc))
            self.event("task.failed", key, error=state["error"])

    async def wave(self, graph: GraphState):
        self.check()
        if self.plan["approval"] and not self.run.get("approved"):
            self.gate(
                "",
                "approve plan",
                dict(plan=self.plan, objective=self.run["objective"], agents=self.run["agents"]),
            )
            self.run["approved"] = True
        states = self.run["states"]
        done = {k for k, s in states.items() if s["status"] in ("completed", "skipped")}
        batch = [
            t for t in self.plan["tasks"] if t["key"] not in done and set(t["dependencies"]) <= done
        ][: self.plan["concurrency"]]
        if batch:
            async with asyncio.TaskGroup() as group:
                for t in batch:
                    group.create_task(self.step(t))
        self.save()
        self.event("checkpoint.saved", states={k: s["status"] for k, s in states.items()})
        for s in states.values():
            if s["status"] == "failed":
                raise ValueError(s["error"])
        self.check()
        if any(s["status"] == "waiting" for s in states.values()):
            raise Waiting()
        remaining = sum(s["status"] == "pending" for s in states.values())
        if remaining and not batch:
            raise ValueError("Blocked graph")
        return {"route": "wave" if remaining else "publish", "remaining": remaining}

    async def publish(self, graph: GraphState):
        self.check()
        deps = {i for t in self.plan["tasks"] for i in t["dependencies"]}
        outputs = [
            s["output"]
            for k, s in self.run["states"].items()
            if k not in deps and s["status"] == "completed"
        ]
        content = "\n\n---\n\n".join(outputs)
        if not content:
            raise ValueError("No terminal output")
        if self.plan["final_approval"]:
            self.gate("", "release artifact", {"content": content})
        path = uid()
        raw = content.encode()
        (root / path).write_bytes(raw)
        self.record(
            "artifacts",
            "artifact.created",
            "",
            path=path,
            name=f"swarmx-{self.id[:8]}.md",
            size=len(raw),
            sha256=hashlib.sha256(raw).hexdigest(),
            media_type="text/markdown",
        )
        self.run["result"] = content
        self.finish("completed")
        return {"route": "done"}

    async def drive(self):
        try:
            async with (
                asyncio.timeout_at(
                    asyncio.get_running_loop().time() + max(0, self.run["deadline"] - time.time())
                ),
                workers,
            ):
                self.check()
                if self.run.get("runtime") == "crewai":
                    from .crew import drive_crew

                    await drive_crew(self)
                    return
                graph = StateGraph(GraphState)
                graph.add_node("wave", self.wave)
                graph.add_node("publish", self.publish)
                graph.add_edge(START, "wave")
                graph.add_conditional_edges(
                    "wave", lambda s: s["route"], {"wave": "wave", "publish": "publish"}
                )
                graph.add_edge("publish", END)
                await graph.compile().ainvoke(
                    {"route": "wave", "remaining": len(self.plan["tasks"])},
                    config={"recursion_limit": 50},
                )
        except Waiting:
            if self.run["status"] == "running":
                self.run["status"] = "waiting"
            self.save()
        except Halt:
            self.save()
        except asyncio.CancelledError:
            if self.run["status"] not in terminal:
                self.finish("cancelled")
            raise
        except Exception as exc:
            self.finish("failed", describe(exc))
        finally:
            jobs.pop(self.id, None)

    def launch(self):
        if self.id in jobs:
            raise ValueError("Checkpoints still being saved")
        self.run["status"] = "running"
        self.save()
        self.event(
            "execution.started"
            if not self.run["calls"] and not self.run["tool_calls"]
            else "execution.resumed"
        )
        jobs[self.id] = (self, asyncio.create_task(self.drive()))
        return self.run


def start(store: Store, request, **meta):
    if len(jobs) >= 20:
        raise ValueError("Execution queue full")
    spec = plan(store, request)
    states = {
        t["key"]: dict(status="pending", iterations=0, tools=[], agent_id=t["agent_id"])
        for t in spec["plan"]["tasks"]
    }
    run = store.add(
        "executions",
        dict(
            **spec,
            **meta,
            states=states,
            deadline=time.time() + spec["plan"]["timeout"],
            status="pending",
            tokens=0,
            cost=0,
            calls=0,
            tool_calls=0,
        ),
    )
    job = Execution(store, run)
    job.event("plan.created", tasks=spec["plan"]["tasks"])
    return job.launch()


def control(store, id, action):
    run = store.get("executions", id)
    if run["status"] in terminal:
        raise ValueError("Execution finished")
    job, task = jobs.get(id, (Execution(store, run), None))
    if action == "cancel":
        job.finish("cancelled")
        if task:
            task.cancel()
        jobs.pop(id, None)
    elif action == "pause" and task:
        job.run["status"] = "paused"
        job.event("execution.paused")
        job.save()
    elif action == "resume" and not task and run["status"] == "paused":
        job.launch()
    else:
        raise ValueError("State does not allow this action")
    return job.run

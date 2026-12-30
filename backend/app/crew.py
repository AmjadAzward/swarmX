"""CrewAI sequences tasks. SwarmX owns model access, policy and checkpoints."""

import asyncio
import os
from concurrent.futures import TimeoutError as FutureTimeout
import time
from .session import Waiting, Halt


async def drive_crew(job):
    os.environ["CREWAI_DISABLE_TELEMETRY"] = "true"
    os.environ["CREWAI_DISABLE_TRACKING"] = "true"
    from crewai import Agent, BaseLLM, Crew, Process, Task

    loop = asyncio.get_running_loop()
    run = job.run
    if job.plan["approval"] and not run.get("approved"):
        job.gate(
            "",
            "approve plan",
            dict(plan=job.plan, objective=run["objective"], agents=run["agents"]),
        )
        run["approved"] = True
        job.save()

    async def execute(key):
        job.check()
        t = next(t for t in job.plan["tasks"] if t["key"] == key)
        state = run["states"][key]
        if state["status"] == "completed":
            return state["output"]
        if not all(run["states"][k]["status"] == "completed" for k in t["dependencies"]):
            raise ValueError("Dependency not ready")
        await job.step(t)
        job.save()
        job.event("checkpoint.saved", states={k: s["status"] for k, s in run["states"].items()})
        if state["status"] == "waiting":
            raise Waiting()
        if state["status"] != "completed":
            raise ValueError(state.get("error", "Crew task interrupted"))
        return state["output"]

    class Boundary(BaseLLM):
        def call(self, messages, **kwargs):
            raise PermissionError("Only mapped tasks can invoke models")

    class ManagedAgent(Agent):
        def execute_task(self, task, context=None, tools=None):
            future = asyncio.run_coroutine_threadsafe(execute(task.name), loop)
            try:
                return future.result(timeout=max(0.1, run["deadline"] - time.time()))
            except FutureTimeout:
                future.cancel()
                raise

    def kickoff():
        agents = []
        tasks = []
        for t in job.plan["tasks"]:
            if run["states"][t["key"]]["status"] == "completed":
                continue
            a = run["agents"][t["agent_id"]]
            member = ManagedAgent(
                role=a["role"],
                goal=a["objective"] or t["instruction"],
                backstory=a["instructions"],
                llm=Boundary(model="swarmx"),
                allow_delegation=False,
                allow_code_execution=False,
                max_retry_limit=0,
                verbose=False,
            )
            agents.append(member)
            tasks.append(
                Task(
                    name=t["key"],
                    description=t["instruction"],
                    expected_output="Validated task deliverable",
                    agent=member,
                )
            )
        if tasks:
            Crew(
                agents=agents,
                tasks=tasks,
                process=Process.sequential,
                cache=False,
                memory=False,
                share_crew=False,
                tracing=False,
                verbose=False,
            ).kickoff()

    try:
        await asyncio.to_thread(kickoff)
    except Exception:
        if any(s["status"] == "waiting" for s in run["states"].values()):
            raise Waiting() from None
        if run["status"] != "running":
            raise Halt() from None
        raise
    if any(s["status"] != "completed" for s in run["states"].values()):
        raise ValueError("Incomplete CrewAI run")
    await job.publish({"route": "publish", "remaining": 0})

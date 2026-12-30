import asyncio
import time
import logging
from sqlalchemy import select
from .store import engine, records, Store
from .runtime import Execution, jobs, start, terminal, describe
from .models import Run, Schedule
from .planning import validate


def spaces():
    with engine.connect() as db:
        return list(db.scalars(select(records.c.workspace).distinct()))


def tick(store, recover=False):
    now = time.time()
    runs = store.list("executions", 1000)
    for run in runs:
        if run["status"] in terminal or run["id"] in jobs:
            continue
        job = Execution(store, run)
        if run["deadline"] <= now:
            job.finish("failed", "Execution expired")
        elif recover and run["status"] in ("running", "pending", "paused"):
            if any(s["status"] == "running" or s.get("inflight") for s in run["states"].values()):
                job.finish(
                    "failed", "Interrupted in flight. Review before starting a new execution."
                )
            else:
                run["status"] = "paused"
                job.event("execution.recovered")
                job.save()
    for schedule in store.list("schedules", 500):
        if schedule["archived"] or not schedule["enabled"] or schedule["next_run"] > now:
            continue
        if any(
            r.get("schedule_id") == schedule["id"] and r["status"] not in terminal for r in runs
        ):
            continue
        try:
            validate(store, "schedules", schedule)
            spec = Schedule.model_validate(
                {k: schedule[k] for k in Schedule.model_fields if k in schedule}
            )
            following = spec.following(now)
            run = start(
                store,
                Run(workflow_id=schedule["workflow_id"], objective=schedule["objective"]),
                schedule_id=schedule["id"],
            )
            schedule.update(
                last_run=run["id"],
                enabled=bool(spec.cron or spec.interval),
                next_run=following,
                error=None,
            )
        except Exception as exc:
            schedule.update(enabled=False, error=describe(exc))
        store.save("schedules", schedule)
    for kind in ["memory", "knowledge"]:
        for item in store.list(kind, 1000):
            if item["expires"] is not None and item["expires"] <= now:
                store.remove(kind, item["id"])


async def loop():
    first = True
    while True:
        try:
            for name in spaces():
                tick(Store(name), first)
            first = False
        except Exception as exc:
            logging.error("Scheduler tick failed (%s)", type(exc).__name__)
        await asyncio.sleep(5)

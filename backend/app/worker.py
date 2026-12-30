"""Dispatch only pure operations. Workflow authority stays with the API."""

import asyncio
import os
import time
from celery import Celery
from . import providers, tools

broker = os.environ["SWARM_REDIS"]
app = Celery("swarmx", broker=broker, backend=broker)
app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    result_expires=300,
    worker_prefetch_multiplier=1,
    task_publish_retry=False,
    broker_connection_timeout=3,
    task_time_limit=310,
    task_default_queue="swarmx",
    worker_hijack_root_logger=False,
)


@app.task(name="swarmx.compute", ignore_result=False)
def compute(operation, payload, deadline):
    async def run():
        if deadline <= time.time():
            raise TimeoutError
        async with asyncio.timeout(deadline - time.time()):
            if operation == "model":
                agent, system, data = payload
                return await providers.invoke(agent, system, data)
            if operation == "builtin" and payload[0] in tools.HANDLERS:
                return await tools.execute(*payload)
            raise PermissionError

    try:
        return asyncio.run(run())
    except Exception as exc:
        raise RuntimeError("Worker operation failed: " + type(exc).__name__) from None


async def dispatch(operation, payload, deadline):
    result = await asyncio.to_thread(
        compute.apply_async,
        args=(operation, payload, deadline),
        expires=max(0, deadline - time.time()),
        argsrepr="(redacted)",
        kwargsrepr="{}",
        retry=False,
    )
    try:
        while not await asyncio.to_thread(result.ready):
            await asyncio.sleep(0.15)
        return await asyncio.to_thread(result.get, timeout=2)
    except asyncio.CancelledError:
        await asyncio.to_thread(result.revoke, terminate=False)
        raise
    finally:
        await asyncio.to_thread(result.forget)

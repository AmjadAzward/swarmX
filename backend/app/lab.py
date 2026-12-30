from fastapi import APIRouter
from .executions import DB
from .models import Strict, Text, Name
from pydantic import Field
from .runtime import terminal

router = APIRouter()


class Experiment(Strict):
    executions: list[Name] = Field(min_length=1, max_length=20)
    reference: Text
    exact: bool = False


def measure(store, data):
    rows = []
    objective = None
    for id in dict.fromkeys(data.executions):
        run = store.get("executions", id)
        if run["status"] not in terminal:
            raise ValueError("Wait for the execution to finish")
        if objective and objective != run["objective"]:
            raise ValueError("Objectives differ")
        objective = run["objective"]
        passed = run["status"] == "completed"
        output = run.get("result", "").strip()
        match = (
            output == data.reference
            if data.exact
            else data.reference.casefold() in output.casefold()
        )
        rows.append(
            dict(
                execution=id,
                completed=passed,
                match=passed and match,
                strategy=run["strategy"],
                seconds=run["finished"] - run["created"],
                model_calls=run["calls"],
                tool_calls=run["tool_calls"],
                tokens_charged_to_budget=run["tokens"],
                cost_reserved_or_estimated=run["cost"] if run["calls"] and run["cost"] else None,
            )
        )
    return dict(
        reference=data.reference,
        criterion="exact" if data.exact else "contains",
        objective=objective,
        results=rows,
        score=sum(row["match"] for row in rows) / len(rows),
        completion=sum(row["completed"] for row in rows) / len(rows),
    )


@router.post("/evaluations")
async def evaluate(data: Experiment, store: DB):
    return store.add("evaluations", measure(store, data))


@router.post("/benchmarks")
async def compare(data: Experiment, store: DB):
    if len(set(data.executions)) < 2:
        raise ValueError("Choose at least two runs")
    return store.add("benchmarks", measure(store, data))

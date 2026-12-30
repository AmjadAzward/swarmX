import re
from .models import Team, Workflow, Task, Run
from .tools import registry
from .store import Store


def active(store, kind, id):
    obj = store.get(kind, id)
    if obj["archived"]:
        raise ValueError(f"Archived {kind} record")
    return obj


def validate(store, kind, data):
    if set(data.get("tools", [])) - registry().keys():
        raise ValueError("Unknown or disabled tool")
    if kind == "agents" and data.get("prompt_id"):
        active(store, "prompts", data["prompt_id"])
    if kind == "schedules":
        if active(store, "workflows", data["workflow_id"])["version"] != data["workflow_version"]:
            raise ValueError("Workflow version changed")
    ids = [t["agent_id"] for t in data.get("tasks", [])] or data.get("agent_ids", [])
    for id in ids:
        agent = active(store, "agents", id)
        if (
            kind in ("teams", "workflows")
            and agent["provider"] == "local"
            and agent["model"] not in data["tools"]
        ):
            raise ValueError("Grant " + agent["model"] + " to this group")
    if (
        kind == "teams"
        and data["strategy"] == "hierarchical"
        and not active(store, "agents", data["leader"] or ids[0])["delegate"]
    ):
        raise ValueError("Leader needs delegation permission")


def decompose(agents, team: Team, objective: str):
    ids = team.agent_ids
    lead = team.leader or ids[0]
    others = [i for i in ids if i != lead]
    tasks = []

    def assign(id, dependencies, instruction):
        task = Task(
            key=f"t{len(tasks) + 1}",
            agent_id=id,
            instruction=instruction,
            dependencies=dependencies,
        )
        tasks.append(task)
        return task.key

    def responsibility(i):
        a = agents[i]
        return a["objective"] or a["role"] + " · produce your contribution to the objective"

    if team.strategy == "hierarchical":
        if not agents[lead]["delegate"]:
            raise ValueError("Delegation denied")
        start = assign(
            lead,
            [],
            "Break the objective into one assignment per role: "
            + ", ".join(agents[i]["role"] for i in others),
        )
        work = [assign(i, [start], responsibility(i)) for i in others]
        assign(
            lead,
            work,
            "Review the delegated outputs for completeness and synthesize the deliverable.",
        )
    elif team.strategy == "consensus":
        proposals = [assign(i, [], responsibility(i)) for i in others]
        assign(
            lead,
            proposals,
            "Compare proposals for accuracy, evidence and relevance. Resolve or record disagreements.",
        )
    elif team.strategy == "debate":
        first = assign(lead, [], "Draft a proposal that satisfies the objective.")
        critique = [
            assign(i, [first], "Critique the proposal and identify unsupported assumptions.")
            for i in others
        ]
        assign(
            lead,
            [first, *critique],
            "Revise the proposal using the critiques. Document unresolved issues.",
        )
    elif team.strategy == "dynamic":
        words = set(re.findall(r"\w+", objective.lower()))

        def rank(i):
            return len(words.intersection(re.findall(r"\w+", responsibility(i).lower())))

        agent = max(ids, key=rank)
        assign(agent, [], responsibility(agent))
    else:
        deps = []
        for i in ids:
            key = assign(i, deps, responsibility(i))
            if team.strategy == "sequential":
                deps = [key]
    return tasks


def plan(store: Store, request: Run):
    if request.agent_id:
        agent = active(store, "agents", request.agent_id)
        source = agent
        flow = Workflow(
            name=agent["name"],
            tools=agent["tools"],
            tasks=[
                Task(
                    key="t1", agent_id=agent["id"], instruction=agent["objective"] or agent["role"]
                )
            ],
        )
    elif request.team_id:
        source = active(store, "teams", request.team_id)
        team = Team.model_validate({k: source[k] for k in Team.model_fields if k in source})
        agents = {i: active(store, "agents", i) for i in team.agent_ids}
        flow = Workflow(
            **team.model_dump(exclude={"runtime", "leader", "agent_ids", "strategy"}),
            tasks=decompose(agents, team, request.objective),
        )
    else:
        source = active(store, "workflows", request.workflow_id)
        flow = Workflow.model_validate({k: source[k] for k in Workflow.model_fields})
    runtime = source.get("runtime", "langgraph") if request.team_id else "langgraph"
    if runtime == "crewai":
        from importlib.util import find_spec

        if not find_spec("crewai"):
            raise ValueError("Install the optional crew extra")
    data = flow.model_dump()
    validate(store, "workflows", data)
    agents = {t.agent_id: active(store, "agents", t.agent_id) for t in flow.tasks}
    for a in agents.values():
        validate(store, "agents", a)
        if a["prompt_id"]:
            a["prompt"] = active(store, "prompts", a["prompt_id"])
    return dict(
        runtime=runtime,
        plan=data,
        agents=agents,
        request=request.model_dump(),
        objective=request.objective,
        source_version=source["version"],
        strategy=source.get("strategy", "graph"),
    )

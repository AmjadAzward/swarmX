from .models import Agent, Workflow, Task, Team
from .tools import HANDLERS, registry

PACKS = {
    "Research intelligence": [
        "Research Planner",
        "Research Specialist",
        "Source Verifier",
        "Analyst",
        "Report Writer",
    ],
    "Software engineering": [
        "Product Analyst",
        "Software Architect",
        "Developer",
        "Code Reviewer",
        "Testing Engineer",
        "Documentation Writer",
    ],
    "Data intelligence": [
        "Data Engineer",
        "Data Analyst",
        "Statistical Reviewer",
        "Visualization Specialist",
        "Report Writer",
    ],
    "Business strategy": [
        "Business Analyst",
        "Market Researcher",
        "Risk Reviewer",
        "Strategy Planner",
        "Report Writer",
    ],
    "Document review": [
        "Document Extractor",
        "Information Analyst",
        "Consistency Reviewer",
        "Summary Writer",
    ],
    "Content production": ["Content Strategist", "Researcher", "Writer", "Editor", "Fact Checker"],
    "IT support": [
        "Incident Classifier",
        "Troubleshooting Specialist",
        "Knowledge Base Researcher",
        "Resolution Reviewer",
        "Documentation Agent",
    ],
    "Project management": [
        "Requirements Analyst",
        "Task Planner",
        "Dependency Analyst",
        "Risk Reviewer",
        "Project Coordinator",
    ],
}


def template(role):
    action = "Produce a concise deliverable with assumptions and source references."
    if any(s in role for s in ["Reviewer", "Checker", "Verifier", "Editor", "Testing"]):
        action = "Check each material claim or requirement against the supplied evidence. List defects, severity and specific corrections."
    elif any(s in role for s in ["Planner", "Coordinator", "Strategist", "Architect"]):
        action = "Break the goal into ordered milestones. Specify dependencies, risks, owners and acceptance checks."
    elif any(s in role for s in ["Analyst", "Engineer", "Research", "Extractor"]):
        action = "Extract relevant facts from available inputs. Separate observations from inference and identify missing evidence."
    return f"You are the {role}. {action} Work from provided data only. Do not claim external operations or access."


def seed(store):
    for w in store.list("workflows"):
        if w["name"] == "Document pulse":
            return w
    tasks = []
    ids = []
    tools = ["text.metrics", "text.keywords", "markdown.report"]
    if not set(tools) <= registry().keys():
        raise ValueError("Demo tools disabled")
    for i, (name, tool) in enumerate(
        zip(["Text analyst", "Keyword analyst", "Report builder"], tools)
    ):
        a = Agent(name=name, role=name, provider="local", model=tool, tools=[tool])
        id = store.add("agents", a.model_dump())["id"]
        ids.append(id)
        tasks.append(
            Task(
                key=f"t{i + 1}",
                agent_id=id,
                instruction=name,
                dependencies=["t1", "t2"] if i == 2 else [],
                approval=i == 2,
            )
        )
    store.add(
        "teams",
        Team(
            name="Text inspection", agent_ids=ids[:2], strategy="parallel", tools=tools[:2]
        ).model_dump(),
    )
    return store.add(
        "workflows",
        Workflow(
            name="Document pulse",
            description="Count words and extract keywords in parallel, then approve the report.",
            tasks=tasks,
            tools=tools,
        ).model_dump(),
    )


def install(store, name, provider, model):
    if name not in PACKS or provider == "local" or model in HANDLERS:
        raise ValueError("Choose an AI provider, model and team pack")
    agents = [
        Agent(
            name=role,
            role=role,
            objective=template(role),
            instructions=template(role),
            provider=provider,
            model=model,
        )
        for role in PACKS[name]
    ]
    ids = [store.add("agents", a.model_dump())["id"] for a in agents]
    return store.add("teams", Team(name=name, agent_ids=ids, approval=True).model_dump())

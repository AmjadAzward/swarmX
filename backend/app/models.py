from graphlib import TopologicalSorter, CycleError
from typing import Literal, Annotated
from pydantic import BaseModel, ConfigDict, Field, model_validator
from jsonschema import Draft202012Validator, SchemaError

Name = Annotated[str, Field(min_length=1, max_length=128)]
Text = Annotated[str, Field(min_length=1, max_length=16000)]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, allow_inf_nan=False)


class Named(Strict):
    name: Name
    description: str = Field("", max_length=2000)
    archived: bool = False


class Agent(Named):
    role: Name
    objective: str = ""
    instructions: Text = "Fulfil the assigned task. Include evidence and disclose uncertainties."
    provider: Literal[
        "openai", "anthropic", "gemini", "groq", "openrouter", "ollama", "custom", "local", "apple"
    ]
    model: Name
    temperature: float | None = Field(None, ge=0, le=2)
    max_tokens: int = Field(512, ge=1, le=16384)
    context: int = Field(8192, ge=512, le=128000)
    tools: list[Name] = Field(default_factory=list, max_length=20)
    memory: bool = False
    approval: bool = False
    delegate: bool = False
    retries: int = Field(0, ge=0, le=3)
    timeout: int = Field(60, ge=1, le=300)
    iterations: int = Field(3, ge=1, le=8)
    output_schema: dict | None = None
    prompt_id: str | None = None

    @model_validator(mode="after")
    def validate_agent(self):
        if self.provider == "local" and (
            self.model not in self.tools or self.model.startswith(("mcp.", "connector."))
        ):
            raise ValueError("Select a permitted built-in for local processing")
        if self.output_schema is not None:
            validate_schema(self.output_schema)
        return self


def validate_schema(schema):
    def check(item):
        if isinstance(item, dict):
            if any(
                k in item
                for k in ("$ref", "$dynamicRef", "$schema", "pattern", "patternProperties")
            ):
                raise ValueError("Use inline schemas without references or regular expressions")
            for child in item.values():
                check(child)
        if isinstance(item, list):
            for child in item:
                check(child)

    check(schema)
    try:
        Draft202012Validator.check_schema(schema)
    except SchemaError:
        raise ValueError("Invalid output schema") from None


class Limits(Named):
    objective: str = ""
    tools: list[Name] = Field(default_factory=list, max_length=40)
    max_tasks: int = Field(20, ge=1, le=40)
    max_calls: int = Field(25, ge=1, le=100)
    max_tools: int = Field(25, ge=0, le=100)
    max_tokens: int = Field(50000, ge=1, le=500000)
    max_cost: float | None = Field(None, gt=0)
    concurrency: int = Field(3, ge=1, le=8)
    timeout: int = Field(600, ge=5, le=3600)
    approval: bool = False
    final_approval: bool = False


class Team(Limits):
    runtime: Literal["langgraph", "crewai"] = "langgraph"
    agent_ids: list[Name] = Field(min_length=1, max_length=12)
    leader: str | None = None
    strategy: Literal[
        "sequential", "parallel", "hierarchical", "consensus", "debate", "dynamic"
    ] = "sequential"

    @model_validator(mode="after")
    def membership(self):
        if self.runtime == "crewai" and self.strategy != "sequential":
            raise ValueError("CrewAI supports sequential teams only")
        if len(set(self.agent_ids)) != len(self.agent_ids) or (
            self.leader and self.leader not in self.agent_ids
        ):
            raise ValueError("Team members must be unique and include the leader")
        if self.strategy in ("hierarchical", "consensus", "debate") and len(self.agent_ids) < 2:
            raise ValueError("Select at least two members")
        return self


class Task(Strict):
    key: Name
    agent_id: Name
    instruction: Text
    dependencies: list[Name] = Field(default_factory=list, max_length=40)
    approval: bool = False
    contains: str = ""
    x: float | None = None
    y: float | None = None


class Workflow(Limits):
    tasks: list[Task] = Field(min_length=1, max_length=40)

    @model_validator(mode="after")
    def validate_graph(self):
        graph = {t.key: t.dependencies for t in self.tasks}
        if (
            len(graph) != len(self.tasks)
            or len(graph) > self.max_tasks
            or len({t.agent_id for t in self.tasks}) > 12
        ):
            raise ValueError("Duplicate task key or plan exceeds limits")
        for deps in graph.values():
            if not set(deps) <= graph.keys() or len(deps) != len(set(deps)):
                raise ValueError("Missing or repeated dependency")
        try:
            tuple(TopologicalSorter(graph).static_order())
        except CycleError:
            raise ValueError("Cyclic task dependencies") from None
        return self


class Run(Strict):
    objective: Text
    agent_id: str | None = None
    team_id: str | None = None
    workflow_id: str | None = None

    @model_validator(mode="after")
    def one_target(self):
        if sum(bool(i) for i in (self.agent_id, self.team_id, self.workflow_id)) != 1:
            raise ValueError("Select one execution target")
        return self


class Note(Named):
    content: Annotated[str, Field(min_length=1, max_length=100000)]
    agent_ids: list[Name] = Field(default_factory=list, max_length=12)
    expires: float | None = None


class Schedule(Named):
    cron: str = Field("", max_length=100)
    timezone: Name = "UTC"

    def following(self, now):
        from datetime import datetime
        from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
        from croniter import croniter

        if not self.cron:
            return now + self.interval
        if self.interval or len(self.cron.split()) != 5:
            raise ValueError("Use a five-field cron expression with interval zero")
        try:
            start = datetime.fromtimestamp(now, ZoneInfo(self.timezone))
            return (
                croniter(self.cron, start, max_years_between_matches=8)
                .get_next(datetime)
                .timestamp()
            )
        except (ZoneInfoNotFoundError, ValueError, OverflowError, OSError):
            raise ValueError("Invalid cron schedule or time zone") from None

    workflow_id: Name
    objective: Text
    next_run: float
    interval: int = Field(0, ge=0, le=31536000)
    enabled: bool = True
    workflow_version: int = Field(ge=1)

    @model_validator(mode="after")
    def rate(self):
        self.following(self.next_run)
        if 0 < self.interval < 60:
            raise ValueError("Minimum repeat interval is 60 seconds")
        return self


definitions = {
    "agents": Agent,
    "teams": Team,
    "workflows": Workflow,
    "prompts": Note,
    "memory": Note,
    "knowledge": Note,
    "schedules": Schedule,
}

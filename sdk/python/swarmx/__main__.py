import argparse
import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from . import SwarmXClient, Resource


def main():
    parser = argparse.ArgumentParser(description="SwarmX API client")
    sub = parser.add_subparsers(required=True, dest="resource")
    run = sub.add_parser("run")
    group = run.add_mutually_exclusive_group(required=True)
    for target in ["agent", "team", "workflow"]:
        group.add_argument("--" + target)
    run.add_argument("--objective", required=True)
    for name in [
        "agents",
        "teams",
        "workflows",
        "approvals",
        "artifacts",
        "executions",
        "mcp",
        "usage",
        "tools",
        "providers",
        "memory",
        "knowledge",
        "prompts",
        "schedules",
        "benchmarks",
        "evaluations",
    ]:
        p = sub.add_parser(name)
        p.add_argument(
            "action",
            nargs="?",
            default="list",
            choices=[
                "list",
                "get",
                "create",
                "status",
                "logs",
                "cancel",
                "pause",
                "resume",
                "approve",
                "reject",
                "download",
                "validate",
                "wait",
            ],
        )
        p.add_argument("id", nargs="?")
    args = parser.parse_args()
    c = SwarmXClient()
    try:
        if args.resource == "run":
            result = c.executions.start(
                agent_id=args.agent,
                team_id=args.team,
                workflow_id=args.workflow,
                objective=args.objective,
            )
        else:
            r: Resource = getattr(c, args.resource)
            op = args.action
            if op != "list" and not args.id:
                parser.error("Provide an ID or JSON file")
            if op == "list":
                result = r.list()
            elif op == "create":
                result = r.create(**json.loads(Path(args.id).read_text()))
            elif op in ("status", "get"):
                result = r.get(args.id)
            elif op == "wait":
                result = r.wait(args.id)
            elif op == "logs":
                result = r.call("GET", args.id, "events")
            elif op == "download":
                if not args.id.isalnum():
                    parser.error("Invalid artifact ID")
                with open(args.id + ".md", "xb") as f:
                    f.write(r.download(args.id))
                return
            else:
                result = r.call("POST", args.id, op)
        print(json.dumps(result, indent=2))
    except HTTPError as e:
        parser.error(e.read().decode())
    except (URLError, OSError, ValueError) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()

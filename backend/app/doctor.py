"""Check configuration without importing service clients or opening connections."""

from importlib.util import find_spec
import json
import math
import os
import re
from shutil import which
from urllib.parse import urlsplit

ROLES = {"owner", "developer", "operator", "viewer", "reviewer"}


def valid_identity(key, identity):
    return (
        len(key) >= 24
        and key.isascii()
        and key.isprintable()
        and " " not in key
        and isinstance(identity, dict)
        and isinstance(identity.get("role"), str)
        and identity["role"] in ROLES
        and isinstance(identity.get("workspace"), str)
        and re.fullmatch("[a-zA-Z0-9_-]{1,48}", identity["workspace"]) is not None
    )


def has_price(row):
    return isinstance(row, dict) and all(
        type(row.get(k)) in (int, float) and 0 <= row[k] < math.inf for k in ("input", "output")
    )


def check(env, docker=False):
    errors = []

    def mapping(name):
        try:
            value = json.loads(env.get(name, "{}"))
            if isinstance(value, dict):
                return value
        except ValueError:
            pass
        errors.append(name + " must be a JSON object.")
        return {}

    keys = mapping("SWARM_KEYS")
    if docker and not keys:
        errors.append("SWARM_KEYS is required in .env for Docker.")
    if any(not valid_identity(k, v) for k, v in keys.items()):
        errors.append(
            "SWARM_KEYS needs a key of at least 24 printable ASCII characters without spaces, a valid workspace and a supported role."
        )
    if not env.get("SWARM_WORKERS", "3").isascii() or not re.fullmatch(
        "[1-9][0-9]{0,5}", env.get("SWARM_WORKERS", "3")
    ):
        errors.append("SWARM_WORKERS must be a positive integer of up to six digits.")
    if any(not has_price(p) for p in mapping("SWARM_PRICES").values()):
        errors.append("SWARM_PRICES needs finite, nonnegative numeric input and output prices.")
    for name in ("CUSTOM_URL", "OLLAMA_URL", "SWARM_REDIS", "SWARM_ORIGINS"):
        if name not in env:
            continue
        for value in env[name].split(",") if name == "SWARM_ORIGINS" else [env[name]]:
            try:
                parsed = urlsplit(value)
                schemes = {"redis", "rediss"} if name == "SWARM_REDIS" else {"http", "https"}
                if (
                    not parsed.hostname
                    or parsed.scheme not in schemes
                    or parsed.port == 0
                    or any(c.isspace() for c in value)
                ):
                    raise ValueError
                if name == "SWARM_ORIGINS" and (
                    parsed.path or parsed.query or parsed.fragment or parsed.username
                ):
                    raise ValueError
            except ValueError:
                errors.append(name + " contains an invalid URL or origin.")
                break
    for name in ("SWARM_MCP", "SWARM_CONNECTORS"):
        for row in mapping(name).values():
            if not isinstance(row, dict) or type(row.get("enabled", False)) is not bool:
                errors.append(name + " requires named settings with boolean enabled flags.")
                break
            if name == "SWARM_MCP" and (
                not isinstance(row.get("tools"), list) or not row.get("url")
            ):
                errors.append("Each SWARM_MCP entry needs a URL and tool list.")
                break
    return errors


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--docker", action="store_true")
    args = parser.parse_args()
    errors = check(os.environ, args.docker)
    if args.docker:
        if not which("docker"):
            errors.append("Install Docker with Compose.")
    else:
        if not which("node") or not which("npm"):
            errors.append("Install Node.js with npm.")
        if os.getenv("SWARM_REDIS") and not find_spec("celery"):
            errors.append("Install the worker extra for SWARM_REDIS.")
    for message in errors:
        print("ERROR", message)
    if errors:
        return 1
    print(
        "Offline configuration checks passed. Service reachability and credentials were not tested."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

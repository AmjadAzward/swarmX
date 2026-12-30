"""Make a single real inference request using a selected backend adapter."""

import argparse
import asyncio
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from app import providers
from app.models import Agent


async def verify():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("provider", choices=providers.BASES)
    parser.add_argument("model", nargs="?")
    args = parser.parse_args()
    if not args.model:
        print(json.dumps(await providers.models(args.provider), indent=2))
        return
    agent = Agent(
        name="Verification",
        role="Reader",
        provider=args.provider,
        model=args.model,
        max_tokens=128,
    )
    async with asyncio.timeout(120):
        text, usage = await providers.invoke(
            agent.model_dump(),
            "Reply with the requested word only.",
            "What is the capital city of Italy?",
        )
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Empty response")
    print(json.dumps({"answer": text, "usage": usage}, indent=2))


if __name__ == "__main__":
    asyncio.run(verify())

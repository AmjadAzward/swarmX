import asyncio
import platform
import shutil
from pathlib import Path
import os
import json
import httpx
import time

BASES = {
    "apple": "system-default",
    "openai": "https://api.openai.com/v1",
    "groq": "https://api.groq.com/openai/v1",
    "gemini": "https://generativelanguage.googleapis.com/v1beta/openai",
    "openrouter": "https://openrouter.ai/api/v1",
    "anthropic": "https://api.anthropic.com/v1",
    "ollama": os.getenv("OLLAMA_URL", "http://127.0.0.1:11434/v1"),
    "custom": os.getenv("CUSTOM_URL", ""),
}
PRICES = json.loads(os.getenv("SWARM_PRICES", "{}"))


def available(name):
    if name == "apple":
        return (
            platform.system() == "Darwin"
            and platform.machine() == "arm64"
            and int(platform.mac_ver()[0].split(".")[0]) >= 26
            and bool(shutil.which("swift"))
        )
    return bool(
        BASES.get(name) and (name in ("ollama", "custom") or os.getenv(name.upper() + "_API_KEY"))
    )


async def request(name: str, path: str, body: dict | None = None):
    if not available(name):
        raise ValueError("Provider is not configured")
    key = os.getenv(name.upper() + "_API_KEY")
    headers = {}
    if name == "anthropic":
        headers = {"x-api-key": key, "anthropic-version": "2023-06-01"}
    elif key:
        headers = {"Authorization": "Bearer " + key}
    async with httpx.AsyncClient(timeout=120 if body else 5, trust_env=False) as client:
        response = await client.request(
            "POST" if body else "GET", BASES[name].rstrip("/") + path, json=body, headers=headers
        )
        response.raise_for_status()
        return response.json()


async def apple(payload=None):
    if not available("apple"):
        raise ValueError("Apple Foundation Models requires macOS 26 and Swift")
    args = ["swift", str(Path(__file__).with_name("FoundationModel.swift"))]
    if payload is None:
        args.append("--check")
    process = await asyncio.create_subprocess_exec(
        *args,
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.DEVNULL,
        env={k: os.environ[k] for k in ("HOME", "PATH", "TMPDIR") if k in os.environ},
    )
    try:
        async with asyncio.timeout(90):
            out, _ = await process.communicate(json.dumps(payload).encode())
    finally:
        if process.returncode is None:
            process.kill()
            await process.wait()
    if process.returncode:
        raise ValueError("Apple model unavailable or request rejected")
    return out.decode().strip()


async def models(name):
    if name == "apple":
        return [await apple()]
    return sorted(row["id"] for row in (await request(name, "/models"))["data"])


def price(agent, inputs, outputs):
    rates = PRICES.get(agent["provider"] + "/" + agent["model"])
    if not rates or inputs is None or outputs is None:
        return None
    return (inputs * rates["input"] + outputs * rates["output"]) / 1000000


async def invoke(agent: dict, system: str, data: str):
    provider = agent["provider"]
    if provider == "apple":
        if agent["model"] != "system-default":
            raise ValueError("Unknown Apple model")
        start = time.monotonic()
        text = await apple(
            dict(
                system=system,
                data=data,
                maxTokens=agent["max_tokens"],
                temperature=agent["temperature"],
            )
        )
        return text, dict(
            input=None,
            output=None,
            cached=None,
            provider=provider,
            model=agent["model"],
            seconds=time.monotonic() - start,
            estimated_usd=None,
            pricing=None,
        )
    native = provider == "anthropic"
    body = {"model": agent["model"], "messages": [{"role": "user", "content": data}]}
    if agent["temperature"] is not None:
        body["temperature"] = agent["temperature"]
    body["max_completion_tokens" if provider == "openai" else "max_tokens"] = agent["max_tokens"]
    if native:
        body["system"] = system
    else:
        body["messages"].insert(0, {"role": "system", "content": system})
    start = time.monotonic()
    result = await request(provider, "/messages" if native else "/chat/completions", body)
    if native:
        text = "\n".join(b["text"] for b in result["content"] if b["type"] == "text")
    else:
        text = result["choices"][0]["message"]["content"]
    usage = result.get("usage") or {}
    inputs = usage.get("input_tokens" if native else "prompt_tokens")
    outputs = usage.get("output_tokens" if native else "completion_tokens")
    return text, dict(
        input=inputs,
        output=outputs,
        cached=usage.get(
            "cache_read_input_tokens",
            (usage.get("prompt_tokens_details") or {}).get("cached_tokens"),
        ),
        provider=provider,
        model=agent["model"],
        seconds=time.monotonic() - start,
        estimated_usd=price(agent, inputs, outputs),
        pricing=PRICES.get(provider + "/" + agent["model"]),
    )

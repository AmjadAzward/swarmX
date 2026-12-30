"""Optional Docker execution. No fallback to the host interpreter."""

import asyncio
import os
import re
import shutil
from uuid import uuid4


def image():
    ref = os.getenv("SWARM_SANDBOX_IMAGE", "")
    if re.fullmatch(r"[a-z0-9][a-z0-9./_-]*@sha256:[a-f0-9]{64}", ref) and shutil.which("docker"):
        return ref
    return None


def command(name):
    ref = image()
    if not ref:
        raise PermissionError("Sandbox unavailable")
    return [
        "docker",
        "run",
        "--pull=never",
        "--rm",
        "-i",
        "--name",
        name,
        "--network=none",
        "--ipc=none",
        "--read-only",
        "--user=65534:65534",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--memory=96m",
        "--memory-swap=96m",
        "--cpus=0.5",
        "--pids-limit=12",
        "--ulimit",
        "nofile=32:32",
        "--ulimit",
        "cpu=3:4",
        "--tmpfs",
        "/tmp:rw,noexec,nosuid,nodev,size=8m",
        "--workdir=/tmp",
        "--log-driver=none",
        "--entrypoint=python3",
        ref,
        "-I",
        "-B",
        "-",
    ]


async def run(source):
    name = "swarmx-" + uuid4().hex
    proc = await asyncio.create_subprocess_exec(
        *command(name),
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
    )
    try:
        async with asyncio.timeout(8):
            proc.stdin.write(source.encode())
            proc.stdin.close()
            output = bytearray()
            while chunk := await proc.stdout.read(4096):
                output.extend(chunk)
                if len(output) > 32000:
                    raise ValueError("Sandbox output limit")
            if await proc.wait():
                raise ValueError("Sandbox failed")
            return output.decode(errors="replace")
    finally:
        if proc.returncode is None:
            proc.kill()
            cleanup = await asyncio.create_subprocess_exec(
                "docker",
                "rm",
                "-f",
                name,
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL,
            )
            try:
                await asyncio.wait_for(cleanup.wait(), 5)
            except TimeoutError:
                cleanup.kill()

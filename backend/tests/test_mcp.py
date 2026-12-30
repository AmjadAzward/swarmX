import asyncio
import socket
import pytest
import uvicorn
from mcp.server.fastmcp import FastMCP


@pytest.mark.asyncio
async def test_local_mcp(monkeypatch):
    from app import tools

    server = FastMCP("test", stateless_http=True)

    @server.tool()
    def double(number: int) -> int:
        return number * 2

    @server.resource("test://guide")
    def guide() -> str:
        return "Guide"

    @server.prompt()
    def review() -> str:
        return "Review the supplied value."

    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        cfg = {"url": f"http://127.0.0.1:{port}/mcp", "enabled": True, "tools": ["double"]}
        monkeypatch.setattr(tools, "SERVERS", {"local": cfg})
        host = uvicorn.Server(uvicorn.Config(server.streamable_http_app(), log_level="error"))
        task = asyncio.create_task(host.serve(sockets=[sock]))
        try:
            async with asyncio.timeout(10):
                while not host.started:
                    await asyncio.sleep(0.01)
                result = await tools.remote("local")
                assert result["tools"][0]["name"] == "double"
                assert result["resources"] and result["prompts"] == ["review"]
                assert "42" in await tools.execute("mcp.local.double", {"number": 21})
                with pytest.raises(PermissionError):
                    await tools.execute("mcp.local.other", {})
                with pytest.raises(PermissionError):
                    tools.authorize(
                        {"tools": []}, {"tools": ["mcp.local.double"]}, "mcp.local.double"
                    )
        finally:
            host.should_exit = True
            await task

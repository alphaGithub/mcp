import json
import logging
from contextlib import AsyncExitStack

from mcp.client.session import ClientSession
from mcp.client.streamable_http import streamable_http_client

import config

logger = logging.getLogger("mcp_clients")


class MCPClientRegistry:
    """Owns one ClientSession per MCP server and dispatches tool calls to the
    session that actually owns each tool name."""

    def __init__(self):
        self._stack = AsyncExitStack()
        self._tool_to_session: dict[str, ClientSession] = {}
        self._openai_tools: list[dict] = []

    async def connect(self):
        for server_name, url in config.MCP_SERVER_URLS.items():
            read, write = await self._stack.enter_async_context(streamable_http_client(url))
            session = await self._stack.enter_async_context(ClientSession(read, write))
            await session.initialize()

            tools = (await session.list_tools()).tools
            for tool in tools:
                if tool.name in self._tool_to_session:
                    raise RuntimeError(
                        f"Duplicate tool name {tool.name!r} from {server_name} "
                        f"(already registered by another server)"
                    )
                self._tool_to_session[tool.name] = session
                self._openai_tools.append(
                    {
                        "type": "function",
                        "function": {
                            "name": tool.name,
                            "description": tool.description or "",
                            "parameters": tool.input_schema,
                        },
                    }
                )
            logger.info("connected to %s (%s): %s", server_name, url, [t.name for t in tools])

    async def close(self):
        await self._stack.aclose()

    def openai_tools(self) -> list[dict]:
        return self._openai_tools

    async def dispatch_tool_call(self, name: str, arguments: dict) -> str:
        session = self._tool_to_session.get(name)
        if session is None:
            return json.dumps({"error": f"unknown tool {name!r}"})

        result = await session.call_tool(name, arguments)
        texts = [block.text for block in result.content if hasattr(block, "text")]
        return "\n".join(texts) if texts else json.dumps({"ok": True})

import json
import logging

from openai import AsyncOpenAI

import config
from mcp_clients import MCPClientRegistry

logger = logging.getLogger("openai_bridge")

MAX_TOOL_ITERATIONS = 8

SYSTEM_PROMPT = (
    "You are a helpful assistant that manages a todo list and can search the web. "
    "You have tools from three different MCP servers: one for reading todos, one for "
    "creating/updating/deleting todos, and one for web search. Use the tools whenever "
    "the user's request requires up-to-date todo data or external information, rather "
    "than guessing."
)

_client = AsyncOpenAI(api_key=config.OPENAI_API_KEY)


async def run_chat(registry: MCPClientRegistry, user_message: str) -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]
    tools = registry.openai_tools()

    for _ in range(MAX_TOOL_ITERATIONS):
        response = await _client.chat.completions.create(
            model=config.OPENAI_MODEL,
            messages=messages,
            tools=tools,
        )
        choice = response.choices[0].message
        messages.append(choice.model_dump(exclude_none=True))

        if not choice.tool_calls:
            return choice.content or ""

        for tool_call in choice.tool_calls:
            name = tool_call.function.name
            args = json.loads(tool_call.function.arguments or "{}")
            logger.info("tool call: %s(%s)", name, args)
            result_text = await registry.dispatch_tool_call(name, args)
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result_text,
                }
            )

    return "Sorry, I got stuck calling tools too many times without a final answer."

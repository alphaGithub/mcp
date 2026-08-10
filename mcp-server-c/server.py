import os

from ddgs import DDGS
from mcp.server import MCPServer

mcp = MCPServer("web-search")


@mcp.tool()
def web_search(query: str, max_results: int = 5) -> list[dict]:
    """Search the web via DuckDuckGo and return matching results.

    Args:
        query: The search query.
        max_results: Maximum number of results to return.
    """
    results = DDGS().text(query, max_results=max_results)
    return [
        {"title": r.get("title", ""), "url": r.get("href", ""), "snippet": r.get("body", "")}
        for r in results
    ]


if __name__ == "__main__":
    port = int(os.environ.get("MCP_SERVER_C_PORT", "8003"))
    mcp.run(transport="streamable-http", port=port)

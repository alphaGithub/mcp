import os

from mcp.server import MCPServer

import todo_store

mcp = MCPServer("todo-reader")


@mcp.tool()
def list_todos(done: bool | None = None) -> list[dict]:
    """List todo items, optionally filtered by completion status.

    Args:
        done: If set, only return todos matching this completion status.
    """
    todos = todo_store.load()["todos"]
    if done is not None:
        todos = [t for t in todos if t["done"] == done]
    return todos


@mcp.tool()
def get_todo(todo_id: int) -> dict:
    """Get a single todo item by its id."""
    for todo in todo_store.load()["todos"]:
        if todo["id"] == todo_id:
            return todo
    return {"error": "not found"}


if __name__ == "__main__":
    port = int(os.environ.get("MCP_SERVER_A_PORT", "8001"))
    mcp.run(transport="streamable-http", port=port)

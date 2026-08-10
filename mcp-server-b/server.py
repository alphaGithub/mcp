import os
from datetime import datetime, timezone

from mcp.server import MCPServer

import todo_store

mcp = MCPServer("todo-writer")


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


@mcp.tool()
def create_todo(title: str) -> dict:
    """Create a new todo item and return it."""
    data = todo_store.load()
    todo = {
        "id": data["next_id"],
        "title": title,
        "done": False,
        "created_at": _now(),
        "updated_at": _now(),
    }
    data["todos"].append(todo)
    data["next_id"] += 1
    todo_store.save(data)
    return todo


@mcp.tool()
def update_todo(todo_id: int, title: str | None = None, done: bool | None = None) -> dict:
    """Update a todo's title and/or done status. Returns the updated todo."""
    data = todo_store.load()
    for todo in data["todos"]:
        if todo["id"] == todo_id:
            if title is not None:
                todo["title"] = title
            if done is not None:
                todo["done"] = done
            todo["updated_at"] = _now()
            todo_store.save(data)
            return todo
    return {"error": "not found"}


@mcp.tool()
def delete_todo(todo_id: int) -> dict:
    """Delete a todo item by id."""
    data = todo_store.load()
    remaining = [t for t in data["todos"] if t["id"] != todo_id]
    if len(remaining) == len(data["todos"]):
        return {"error": "not found"}
    data["todos"] = remaining
    todo_store.save(data)
    return {"deleted": True, "id": todo_id}


if __name__ == "__main__":
    port = int(os.environ.get("MCP_SERVER_B_PORT", "8002"))
    mcp.run(transport="streamable-http", port=port)

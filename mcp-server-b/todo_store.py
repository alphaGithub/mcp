"""Read/write todo storage helper.

Mirrors the JSON shape used by mcp-server-a/todo_store.py — both files must
agree on the shape of data/todos.json since they read/write the same file.
"""

import json
import os
from pathlib import Path

DEFAULT_TODOS_FILE = Path(__file__).resolve().parent.parent / "data" / "todos.json"
TODOS_FILE = Path(os.environ.get("TODOS_FILE", DEFAULT_TODOS_FILE))


def load() -> dict:
    if not TODOS_FILE.exists():
        return {"next_id": 1, "todos": []}
    with open(TODOS_FILE) as f:
        return json.load(f)


def save(data: dict) -> None:
    TODOS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(TODOS_FILE, "w") as f:
        json.dump(data, f, indent=2)

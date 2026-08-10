import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]
OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
HOST_PORT = int(os.environ.get("HOST_PORT", "8000"))
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

MCP_SERVER_URLS = {
    "server-a": os.environ.get("MCP_SERVER_A_URL", "http://127.0.0.1:8001/mcp"),
    "server-b": os.environ.get("MCP_SERVER_B_URL", "http://127.0.0.1:8002/mcp"),
    "server-c": os.environ.get("MCP_SERVER_C_URL", "http://127.0.0.1:8003/mcp"),
}

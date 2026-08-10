import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import config
from mcp_clients import MCPClientRegistry
from openai_bridge import run_chat

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")

registry = MCPClientRegistry()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await registry.connect()
    yield
    await registry.close()


app = FastAPI(lifespan=lifespan)


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str


@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest) -> ChatResponse:
    reply = await run_chat(registry, req.message)
    return ChatResponse(reply=reply)


app.mount("/", StaticFiles(directory=str(config.FRONTEND_DIR), html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=config.HOST_PORT)

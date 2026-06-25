"""
SakhiAI prototype API.

Run locally with:
    uvicorn app.main:app --reload

This exposes a minimal /chat endpoint that drives the agent orchestration
loop. A real deployment would put a channel adapter (WhatsApp, IVR) in front
of this, translating provider-specific webhooks into the same request shape.
"""

from typing import Optional

from fastapi import FastAPI
from pydantic import BaseModel

from app.agents.router_agent import RouterAgent

app = FastAPI(title="SakhiAI", description="Agentic Banking Companion for Last-Mile Digital Adoption")

router_agent = RouterAgent()

# In-memory session store for the prototype. Replace with Redis (as in the
# pitch deck's tech stack) for any real multi-instance deployment.
_SESSIONS: dict[str, dict] = {}


class ChatRequest(BaseModel):
    user_id: str
    message: str
    confirm_checkpoint: Optional[bool] = False


class ChatResponse(BaseModel):
    message: str
    requires_checkpoint: bool
    checkpoint_reason: Optional[str] = None
    task_complete: bool


@app.get("/")
def health_check():
    return {"status": "ok", "service": "SakhiAI"}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    context = _SESSIONS.setdefault(req.user_id, {})

    if req.confirm_checkpoint:
        result = router_agent.confirm_checkpoint(req.user_id, context)
    else:
        result = router_agent.route(req.user_id, req.message, context)
        context.update(result.data)

    if result.task_complete:
        _SESSIONS.pop(req.user_id, None)  # clear session once task is done

    return ChatResponse(
        message=result.message,
        requires_checkpoint=result.requires_checkpoint,
        checkpoint_reason=result.checkpoint_reason,
        task_complete=result.task_complete,
    )

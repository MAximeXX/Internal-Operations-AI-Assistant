from pathlib import Path
from typing import cast

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.models.chat import ChatRequest, ChatResponse
from app.services.conversation_service import ConversationService

router = APIRouter()
templates = Jinja2Templates(directory=Path(__file__).resolve().parents[1] / "templates")


@router.get("/", response_class=HTMLResponse, include_in_schema=False)
async def index(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"demo_mode": request.app.state.settings.demo_mode},
    )


@router.get("/health", tags=["system"])
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/api/chat", response_model=ChatResponse, tags=["assistant"])
async def chat(payload: ChatRequest, request: Request) -> ChatResponse:
    service = cast(ConversationService, request.app.state.conversation_service)
    return await service.handle(payload.session_id, payload.message)

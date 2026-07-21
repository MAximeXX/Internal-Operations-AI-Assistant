import logging
import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import router
from app.core.config import Settings, get_settings
from app.core.logging import configure_logging
from app.services.conversation_service import ConversationService, build_conversation_service

logger = logging.getLogger(__name__)


def error_payload(code: str, message: str) -> dict[str, dict[str, str]]:
    return {"error": {"code": code, "message": message}}


def create_app(
    settings: Settings | None = None,
    conversation_service: ConversationService | None = None,
) -> FastAPI:
    resolved_settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        configure_logging(resolved_settings.log_level)
        app.state.settings = resolved_settings
        app.state.conversation_service = conversation_service or build_conversation_service(
            resolved_settings
        )
        yield

    application = FastAPI(
        title="Internal Operations AI Assistant",
        version="0.1.0",
        lifespan=lifespan,
    )
    application.state.settings = resolved_settings
    if conversation_service is not None:
        application.state.conversation_service = conversation_service
    static_path = Path(__file__).resolve().parent / "static"
    application.mount("/static", StaticFiles(directory=static_path), name="static")
    application.include_router(router)

    @application.middleware("http")
    async def request_context(request: Request, call_next: object) -> object:
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response

    @application.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
        del request, exc
        return JSONResponse(
            status_code=422,
            content=error_payload("validation_error", "Please enter a valid message."),
        )

    @application.exception_handler(Exception)
    async def unexpected_error(request: Request, exc: Exception) -> JSONResponse:
        logger.exception(
            "Unhandled request error",
            extra={"request_id": request.headers.get("X-Request-ID", "unknown")},
        )
        return JSONResponse(
            status_code=500,
            content=error_payload(
                "internal_error", "Something went wrong. Please try again in a moment."
            ),
        )

    return application


app = create_app()

import logging
from datetime import UTC, datetime
from typing import Protocol

import httpx
from pydantic import BaseModel, ValidationError

from app.models.leave import LeaveApiResult, LeaveRequest

logger = logging.getLogger(__name__)


class LeaveApiClient(Protocol):
    async def submit(self, request: LeaveRequest) -> LeaveApiResult: ...


class DemoLeaveApiClient:
    """Deterministic external-boundary substitute for an explicitly labeled demo."""

    def __init__(self, simulate_timeout: bool = False) -> None:
        self._simulate_timeout = simulate_timeout

    async def submit(self, request: LeaveRequest) -> LeaveApiResult:
        del request
        if self._simulate_timeout:
            logger.info("Demo leave API simulated timeout", extra={"outcome": "demo_timeout"})
            return LeaveApiResult(
                success=False,
                mocked=True,
                error_message=(
                    "Mock demo result: the leave service timed out. No request was sent to ReqRes."
                ),
            )
        logger.info("Demo leave API simulated success", extra={"outcome": "demo_success"})
        return LeaveApiResult(
            success=True,
            mocked=True,
            status_code=201,
            reference_id="DEMO-LEAVE-001",
            created_at=datetime(2026, 1, 1, tzinfo=UTC),
        )


class _LeaveApiSuccess(BaseModel):
    id: str
    createdAt: str


class HttpLeaveApiClient:
    def __init__(
        self,
        url: str,
        timeout_seconds: float,
        client: httpx.AsyncClient | None = None,
        api_key: str | None = None,
    ) -> None:
        self._url = url
        self._timeout = timeout_seconds
        self._client = client
        self._api_key = api_key

    async def submit(self, request: LeaveRequest) -> LeaveApiResult:
        headers = {"x-api-key": self._api_key} if self._api_key else None
        try:
            if self._client is None:
                async with httpx.AsyncClient(timeout=self._timeout) as client:
                    response = await client.post(
                        self._url,
                        json=request.api_payload(),
                        headers=headers,
                    )
            else:
                response = await self._client.post(
                    self._url,
                    json=request.api_payload(),
                    timeout=self._timeout,
                    headers=headers,
                )
        except httpx.TimeoutException:
            logger.warning("Leave API timed out", extra={"outcome": "timeout"})
            return LeaveApiResult(
                success=False,
                error_message="The leave service timed out. Please try again.",
            )
        except httpx.RequestError:
            logger.exception("Leave API network error", extra={"outcome": "network_error"})
            return LeaveApiResult(
                success=False,
                error_message="The leave service is currently unreachable. Please try again.",
            )

        if not response.is_success:
            logger.warning(
                "Leave API rejected request",
                extra={"outcome": f"http_{response.status_code}"},
            )
            return LeaveApiResult(
                success=False,
                status_code=response.status_code,
                error_message="The leave service rejected the request. Please try again later.",
            )

        try:
            payload = _LeaveApiSuccess.model_validate(response.json())
            result = LeaveApiResult(
                success=True,
                status_code=response.status_code,
                reference_id=payload.id,
                created_at=payload.createdAt,
            )
        except (ValueError, ValidationError):
            logger.warning("Leave API returned invalid JSON", extra={"outcome": "invalid_response"})
            return LeaveApiResult(
                success=False,
                status_code=response.status_code,
                error_message="The leave service returned an invalid response. Please try again.",
            )

        logger.info("Leave API request succeeded", extra={"outcome": "success"})
        return result

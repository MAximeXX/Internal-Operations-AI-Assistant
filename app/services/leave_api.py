import logging
from typing import Protocol

import httpx
from pydantic import BaseModel, ValidationError

from app.models.leave import LeaveApiResult, LeaveRequest

logger = logging.getLogger(__name__)


class LeaveApiClient(Protocol):
    async def submit(self, request: LeaveRequest) -> LeaveApiResult: ...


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

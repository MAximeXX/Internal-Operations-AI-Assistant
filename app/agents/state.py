import asyncio
from typing import Protocol

from pydantic import BaseModel, Field

from app.models.chat import Intent
from app.models.leave import LeaveApiResult, LeaveFields, LeaveStatus


class ConversationState(BaseModel):
    current_intent: Intent | None = None
    leave_fields: LeaveFields = Field(default_factory=LeaveFields)
    missing_fields: list[str] = Field(default_factory=list)
    validation_errors: dict[str, str] = Field(default_factory=dict)
    awaiting_confirmation: bool = False
    submission_status: LeaveStatus = LeaveStatus.COLLECTING
    last_api_result: LeaveApiResult | None = None
    submitted_fingerprint: str | None = None

    def start_new_leave_request(self) -> None:
        """Clear terminal request data while preserving the conversation session."""
        self.leave_fields = LeaveFields()
        self.missing_fields = []
        self.validation_errors = {}
        self.awaiting_confirmation = False
        self.submission_status = LeaveStatus.COLLECTING
        self.last_api_result = None
        self.submitted_fingerprint = None


class SessionStore(Protocol):
    async def get(self, session_id: str) -> ConversationState: ...

    async def save(self, session_id: str, state: ConversationState) -> None: ...

    async def clear(self, session_id: str) -> None: ...


class InMemorySessionStore:
    """Process-local demo store; replace with Redis for multi-instance deployment."""

    def __init__(self) -> None:
        self._states: dict[str, ConversationState] = {}
        self._lock = asyncio.Lock()

    async def get(self, session_id: str) -> ConversationState:
        async with self._lock:
            state = self._states.get(session_id, ConversationState())
            return state.model_copy(deep=True)

    async def save(self, session_id: str, state: ConversationState) -> None:
        async with self._lock:
            self._states[session_id] = state.model_copy(deep=True)

    async def clear(self, session_id: str) -> None:
        async with self._lock:
            self._states.pop(session_id, None)

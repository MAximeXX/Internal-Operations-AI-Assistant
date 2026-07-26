from enum import StrEnum

from pydantic import BaseModel, Field, field_validator

from app.models.leave import LeaveStatus
from app.models.policy import PolicySource


class Intent(StrEnum):
    POLICY = "policy"
    LEAVE = "leave"
    AMBIGUOUS = "ambiguous"


class IntentDecision(BaseModel):
    intent: Intent
    reason: str


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=128, pattern=r"^[A-Za-z0-9_-]+$")
    message: str = Field(min_length=1, max_length=4000)

    @field_validator("message")
    @classmethod
    def message_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Message must not be blank")
        return value.strip()


class ChatResponse(BaseModel):
    message: str
    intent: Intent
    sources: list[PolicySource] = Field(default_factory=list)
    confirmation_required: bool = False
    leave_status: LeaveStatus | None = None
    success: bool = False
    error: bool = False

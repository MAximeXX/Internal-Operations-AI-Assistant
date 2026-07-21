from enum import StrEnum

from pydantic import BaseModel


class Intent(StrEnum):
    POLICY = "policy"
    LEAVE = "leave"
    AMBIGUOUS = "ambiguous"


class IntentDecision(BaseModel):
    intent: Intent
    reason: str

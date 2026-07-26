from datetime import date, datetime
from enum import StrEnum

from pydantic import BaseModel, EmailStr, Field, model_validator


class LeaveStatus(StrEnum):
    COLLECTING = "collecting"
    AWAITING_CONFIRMATION = "awaiting_confirmation"
    SUBMITTING = "submitting"
    SUBMITTED = "submitted"
    CANCELLED = "cancelled"
    FAILED = "failed"


class LeaveFields(BaseModel):
    employee_email: str | None = None
    leave_type: str | None = None
    start_date: date | None = None
    end_date: date | None = None


class LeaveRequest(BaseModel):
    employee_email: EmailStr
    leave_type: str = Field(min_length=1, max_length=50)
    start_date: date
    end_date: date

    @model_validator(mode="after")
    def validate_date_order(self) -> "LeaveRequest":
        if self.end_date < self.start_date:
            raise ValueError("End date cannot be earlier than start date")
        return self

    def api_payload(self) -> dict[str, str]:
        return {
            "email": str(self.employee_email),
            "leave_type": self.leave_type,
            "start_date": self.start_date.isoformat(),
            "end_date": self.end_date.isoformat(),
        }


class LeaveApiResult(BaseModel):
    success: bool
    mocked: bool = False
    status_code: int | None = None
    reference_id: str | None = None
    created_at: datetime | None = None
    error_message: str | None = None


class LeaveExtraction(BaseModel):
    employee_email: str | None = None
    leave_type: str | None = None
    start_date: str | None = None
    end_date: str | None = None


class LeaveTurn(BaseModel):
    message: str
    confirmation_required: bool = False
    submitted: bool = False
    cancelled: bool = False
    error: bool = False

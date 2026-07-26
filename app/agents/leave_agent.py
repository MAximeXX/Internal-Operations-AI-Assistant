import hashlib
import logging
from datetime import date

import dateparser
from dateparser.search import search_dates
from pydantic import EmailStr, TypeAdapter, ValidationError

from app.agents.leave_commands import is_cancellation, is_confirmation
from app.agents.leave_extractor import LeaveExtractor
from app.agents.state import ConversationState
from app.models.chat import Intent
from app.models.leave import LeaveFields, LeaveRequest, LeaveStatus, LeaveTurn
from app.services.clock import Clock
from app.services.leave_api import LeaveApiClient

logger = logging.getLogger(__name__)

REQUIRED_FIELDS = ("employee_email", "leave_type", "start_date", "end_date")
FIELD_LABELS = {
    "employee_email": "employee email",
    "leave_type": "leave type",
    "start_date": "start date",
    "end_date": "end date",
}


class LeaveAgent:
    def __init__(
        self,
        extractor: LeaveExtractor,
        api_client: LeaveApiClient,
        clock: Clock,
        timezone: str,
    ) -> None:
        self._extractor = extractor
        self._api_client = api_client
        self._clock = clock
        self._timezone = timezone

    async def handle(self, message: str, state: ConversationState) -> LeaveTurn:
        state.current_intent = Intent.LEAVE

        if is_confirmation(message):
            return await self._confirm(state)

        if is_cancellation(message):
            if state.submission_status == LeaveStatus.SUBMITTED:
                return LeaveTurn(
                    message="That leave request was already submitted and cannot be cancelled.",
                    submitted=True,
                )
            state.submission_status = LeaveStatus.CANCELLED
            state.awaiting_confirmation = False
            logger.info("Leave request cancelled", extra={"agent": "leave", "state": "cancelled"})
            return LeaveTurn(message="Your leave request has been cancelled.", cancelled=True)

        if state.submission_status in {LeaveStatus.SUBMITTED, LeaveStatus.CANCELLED}:
            state.start_new_leave_request()
            logger.info(
                "Started new leave request after terminal state",
                extra={"agent": "leave", "state": "collecting"},
            )

        extraction = await self._extractor.extract(
            message,
            state.leave_fields,
            self._clock.now(self._timezone),
        )
        extraction_errors = self._merge_extraction(
            state.leave_fields, extraction.model_dump(exclude_none=True)
        )
        self._validate(state, extraction_errors)

        if state.validation_errors or state.missing_fields:
            state.submission_status = LeaveStatus.COLLECTING
            state.awaiting_confirmation = False
            return LeaveTurn(message=self._follow_up(state))

        state.submission_status = LeaveStatus.AWAITING_CONFIRMATION
        state.awaiting_confirmation = True
        logger.info(
            "Leave request ready for confirmation",
            extra={"agent": "leave", "state": "awaiting_confirmation"},
        )
        return LeaveTurn(
            message=self._confirmation_message(state.leave_fields),
            confirmation_required=True,
        )

    async def _confirm(self, state: ConversationState) -> LeaveTurn:
        if state.submission_status == LeaveStatus.SUBMITTED:
            return LeaveTurn(
                message="This leave request was already submitted; no duplicate was created.",
                submitted=True,
            )
        if state.submission_status not in {
            LeaveStatus.AWAITING_CONFIRMATION,
            LeaveStatus.FAILED,
        }:
            return LeaveTurn(
                message=(
                    "There isn't a complete leave request to submit yet. "
                    "Please provide the missing details."
                )
            )

        self._validate(state)
        if state.validation_errors or state.missing_fields:
            state.submission_status = LeaveStatus.COLLECTING
            state.awaiting_confirmation = False
            return LeaveTurn(message=self._follow_up(state))

        request = LeaveRequest.model_validate(state.leave_fields.model_dump())
        fingerprint = self._fingerprint(request)
        if state.submitted_fingerprint == fingerprint:
            state.submission_status = LeaveStatus.SUBMITTED
            state.awaiting_confirmation = False
            return LeaveTurn(
                message="This leave request was already submitted; no duplicate was created.",
                submitted=True,
            )

        state.submission_status = LeaveStatus.SUBMITTING
        state.awaiting_confirmation = False
        logger.info("Submitting leave request", extra={"agent": "leave", "state": "submitting"})
        result = await self._api_client.submit(request)
        state.last_api_result = result
        if result.success:
            state.submission_status = LeaveStatus.SUBMITTED
            state.submitted_fingerprint = fingerprint
            reference = f" Reference: {result.reference_id}." if result.reference_id else ""
            logger.info("Leave request submitted", extra={"agent": "leave", "state": "submitted"})
            if result.mocked:
                return LeaveTurn(
                    message=(
                        "Mock demo result: no request was sent to ReqRes. "
                        f"The simulated leave submission succeeded.{reference}"
                    ),
                    submitted=True,
                )
            return LeaveTurn(
                message=f"Your leave request was submitted successfully.{reference}",
                submitted=True,
            )

        state.submission_status = LeaveStatus.FAILED
        state.awaiting_confirmation = True
        logger.warning("Leave submission failed", extra={"agent": "leave", "state": "failed"})
        return LeaveTurn(
            message=result.error_message
            or "The leave request could not be submitted. Please try again.",
            confirmation_required=True,
            error=True,
        )

    def _merge_extraction(self, fields: LeaveFields, values: dict[str, str]) -> dict[str, str]:
        errors: dict[str, str] = {}
        if email := values.get("employee_email"):
            fields.employee_email = email
        if leave_type := values.get("leave_type"):
            fields.leave_type = leave_type.strip().title()
        for name in ("start_date", "end_date"):
            if raw_date := values.get(name):
                parsed = self._parse_date(raw_date)
                if parsed:
                    setattr(fields, name, parsed)
                else:
                    setattr(fields, name, None)
                    errors[name] = (
                        f"Please provide a valid {FIELD_LABELS[name]} in YYYY-MM-DD format."
                    )
        return errors

    def _parse_date(self, value: str) -> date | None:
        relative_base = self._clock.now(self._timezone)
        parsed = dateparser.parse(
            value,
            languages=["en"],
            settings={
                "RELATIVE_BASE": relative_base,
                "PREFER_DATES_FROM": "future",
                "RETURN_AS_TIMEZONE_AWARE": False,
            },
        )
        if parsed is None:
            matches = search_dates(
                value,
                languages=["en"],
                settings={
                    "RELATIVE_BASE": relative_base,
                    "PREFER_DATES_FROM": "future",
                    "RETURN_AS_TIMEZONE_AWARE": False,
                },
            )
            parsed = matches[0][1] if matches else None
        return parsed.date() if parsed else None

    @staticmethod
    def _validate(
        state: ConversationState, extraction_errors: dict[str, str] | None = None
    ) -> None:
        fields = state.leave_fields
        errors = dict(extraction_errors or {})
        if fields.employee_email:
            try:
                TypeAdapter(EmailStr).validate_python(fields.employee_email)
            except ValidationError:
                errors["employee_email"] = "Please provide a valid employee email address."
        if fields.start_date and fields.end_date and fields.end_date < fields.start_date:
            errors["end_date"] = "End date cannot be earlier than start date."

        state.validation_errors = errors
        state.missing_fields = [
            name for name in REQUIRED_FIELDS if getattr(fields, name) is None and name not in errors
        ]

    @staticmethod
    def _follow_up(state: ConversationState) -> str:
        parts = list(dict.fromkeys(state.validation_errors.values()))
        missing = [FIELD_LABELS[name] for name in state.missing_fields]
        if missing:
            if len(missing) == 1:
                missing_text = missing[0]
            else:
                missing_text = ", ".join(missing[:-1]) + f", and {missing[-1]}"
            parts.append(f"I still need your {missing_text}.")
        return " ".join(parts)

    @staticmethod
    def _confirmation_message(fields: LeaveFields) -> str:
        return (
            "Please confirm your leave request:\n\n"
            f"Employee email: {fields.employee_email}\n"
            f"Leave type: {fields.leave_type}\n"
            f"Start date: {fields.start_date.isoformat()}\n"
            f"End date: {fields.end_date.isoformat()}\n\n"
            'Reply "confirm" to submit or describe any changes.'
        )

    @staticmethod
    def _fingerprint(request: LeaveRequest) -> str:
        canonical = "|".join(request.api_payload().values())
        return hashlib.sha256(canonical.encode()).hexdigest()

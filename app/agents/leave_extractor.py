import logging
import re
from datetime import datetime, timedelta
from typing import Protocol

from dateparser.search import search_dates
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from app.core.config import Settings
from app.models.leave import LeaveExtraction, LeaveFields
from app.prompts.leave_prompt import LEAVE_EXTRACTION_SYSTEM_PROMPT

logger = logging.getLogger(__name__)

EMAIL_PATTERN = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)
EMAIL_CUE_PATTERN = re.compile(r"\bemail(?:\s+is|\s*:)?\s+(\S+)", re.IGNORECASE)
LEAVE_TYPE_PATTERN = re.compile(
    r"\b(annual|sick|personal|unpaid|parental|bereavement|compassionate)\b",
    re.IGNORECASE,
)
ISO_DATE_PATTERN = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")


class LeaveExtractor(Protocol):
    async def extract(
        self,
        message: str,
        existing: LeaveFields,
        relative_base: datetime,
    ) -> LeaveExtraction: ...


class FallbackLeaveExtractor:
    def __init__(self, primary: LeaveExtractor, fallback: LeaveExtractor) -> None:
        self._primary = primary
        self._fallback = fallback

    async def extract(
        self,
        message: str,
        existing: LeaveFields,
        relative_base: datetime,
    ) -> LeaveExtraction:
        try:
            return await self._primary.extract(message, existing, relative_base)
        except Exception:
            logger.exception("Structured leave extraction failed; using deterministic fallback")
            return await self._fallback.extract(message, existing, relative_base)


class LocalLeaveExtractor:
    async def extract(
        self,
        message: str,
        existing: LeaveFields,
        relative_base: datetime,
    ) -> LeaveExtraction:
        email_match = EMAIL_PATTERN.search(message)
        email_cue_match = EMAIL_CUE_PATTERN.search(message)
        leave_type_match = LEAVE_TYPE_PATTERN.search(message)
        email = email_match.group(0) if email_match else None
        if email is None and email_cue_match:
            email = email_cue_match.group(1).rstrip(".,")

        dates = self._extract_dates(message, relative_base)
        start_date: str | None = None
        end_date: str | None = None
        lowered = message.lower()
        if len(dates) >= 2:
            start_date, end_date = dates[0], dates[1]
        elif dates:
            explicit_end = re.search(r"\bend(?:ing)?(?:\s+date)?\b", lowered)
            explicit_start = re.search(r"\bstart(?:ing)?(?:\s+date)?\b", lowered)
            if explicit_end or "until" in lowered:
                end_date = dates[0]
            elif explicit_start or "from" in lowered:
                start_date = dates[0]
            elif re.search(r"\bto\s+", lowered):
                end_date = dates[0]
            elif existing.start_date is None:
                start_date = dates[0]
            else:
                end_date = dates[0]

        return LeaveExtraction(
            employee_email=email,
            leave_type=leave_type_match.group(1).title() if leave_type_match else None,
            start_date=start_date,
            end_date=end_date,
        )

    @staticmethod
    def _extract_dates(message: str, relative_base: datetime) -> list[str]:
        iso_dates = ISO_DATE_PATTERN.findall(message)
        if iso_dates:
            return iso_dates[:2]

        matches = search_dates(
            message,
            languages=["en"],
            settings={
                "RELATIVE_BASE": relative_base,
                "PREFER_DATES_FROM": "future",
                "RETURN_AS_TIMEZONE_AWARE": False,
            },
        )
        dates = [parsed.date() for _, parsed in matches or []]
        if len(dates) >= 2 and dates[1] < dates[0]:
            weekdays_only = not re.search(r"\b\d{4}\b", message)
            if weekdays_only:
                dates[1] += timedelta(days=7)
        return [value.isoformat() for value in dates[:2]]


class OpenAILeaveExtractor:
    def __init__(self, settings: Settings) -> None:
        model = ChatOpenAI(
            model=settings.openai_model,
            api_key=settings.openai_api_key,
            temperature=0,
        )
        self._model = model.with_structured_output(LeaveExtraction)
        self._prompt = ChatPromptTemplate.from_messages(
            [("system", LEAVE_EXTRACTION_SYSTEM_PROMPT), ("human", "{message}")]
        )

    async def extract(
        self,
        message: str,
        existing: LeaveFields,
        relative_base: datetime,
    ) -> LeaveExtraction:
        del existing, relative_base
        response = await self._model.ainvoke(self._prompt.format_messages(message=message))
        return LeaveExtraction.model_validate(response)

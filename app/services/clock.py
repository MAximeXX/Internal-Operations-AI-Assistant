from datetime import datetime
from typing import Protocol
from zoneinfo import ZoneInfo


class Clock(Protocol):
    def now(self, timezone: str) -> datetime: ...


class SystemClock:
    def now(self, timezone: str) -> datetime:
        return datetime.now(ZoneInfo(timezone))

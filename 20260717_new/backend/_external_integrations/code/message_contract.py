from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Protocol


FINAL_STATUSES = frozenset({"SUCCESS", "ERROR", "CANCELLED"})


@dataclass(frozen=True, slots=True)
class NormalizedMessage:
    sid: str
    message_id: str
    interface_name: str
    namespace: str
    source_system: str
    target_system: str
    module_name: str
    status: str
    start_time: datetime
    end_time: datetime | None
    size_bytes: int | None
    channel_name: str | None = None
    error_text: str | None = None

    @property
    def duration_ms(self) -> int | None:
        if self.end_time is None:
            return None
        return max(0, int((self.end_time - self.start_time).total_seconds() * 1000))

    def to_record(self) -> dict[str, object]:
        result = asdict(self)
        result["start_time"] = self.start_time.isoformat()
        result["end_time"] = self.end_time.isoformat() if self.end_time else None
        result["duration_ms"] = self.duration_ms
        return result


@dataclass(frozen=True, slots=True)
class MessagePage:
    items: tuple[NormalizedMessage, ...]
    capped: bool = False


class MessageSource(Protocol):
    def fetch_messages(
        self,
        *,
        sid: str,
        start: datetime,
        end: datetime,
        limit: int,
    ) -> MessagePage: ...


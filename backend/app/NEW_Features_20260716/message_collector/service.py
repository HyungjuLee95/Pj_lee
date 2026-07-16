from __future__ import annotations

import time
import uuid
from datetime import UTC, datetime, timedelta

from app.NEW_Features_20260716.repository import NewFeatureRepository
from app.core.config import settings
from app.new_integrations_20260716.factory import build_message_source
from app.new_integrations_20260716.message_contract import MessageSource, NormalizedMessage
from app.shared_20260716.scheduler_lock import database_job_lock


class MessageCollectorService:
    def __init__(self, repository: NewFeatureRepository | None = None, source: MessageSource | None = None):
        self.repository = repository or NewFeatureRepository()
        self.source = source or build_message_source()

    def _fetch_window(self, *, sid: str, start: datetime, end: datetime) -> list[NormalizedMessage]:
        page = self.source.fetch_messages(
            sid=sid, start=start, end=end, limit=settings.new_collector_page_size
        )
        if not page.capped:
            return list(page.items)
        if (end - start).total_seconds() <= settings.new_collector_min_split_seconds:
            raise RuntimeError(
                f"{sid} {start.isoformat()}~{end.isoformat()} 구간이 page limit에 도달했습니다. "
                "NEW_COLLECTOR_PAGE_SIZE 또는 실제 WSDL paging 계약을 확인하세요."
            )
        midpoint = start + (end - start) / 2
        return self._fetch_window(sid=sid, start=start, end=midpoint) + self._fetch_window(
            sid=sid, start=midpoint, end=end
        )

    def collect_once(self, sid: str, *, now: datetime | None = None) -> dict[str, object]:
        sid = sid.upper()
        observed_at = (now or datetime.now(UTC)).astimezone(UTC)
        checkpoint = self.repository.checkpoint(sid)
        window_end = observed_at.replace(second=0, microsecond=0)
        if checkpoint and checkpoint.get("last_window_end"):
            last_end = datetime.fromisoformat(checkpoint["last_window_end"])
            window_start = last_end - timedelta(minutes=settings.new_collector_overlap_minutes)
        else:
            window_start = window_end - timedelta(minutes=settings.new_collector_window_minutes)

        owner = f"collector-{uuid.uuid4()}"
        started = time.perf_counter()
        with database_job_lock(f"message-collector:{sid}", owner):
            try:
                messages = self._fetch_window(sid=sid, start=window_start, end=window_end)
                stored = self.repository.store_messages(
                    messages,
                    observed_at=observed_at,
                    long_running_minutes=settings.new_long_running_minutes,
                )
                purged = self.repository.purge_recent(
                    observed_at - timedelta(hours=settings.new_message_retention_hours)
                )
                elapsed_ms = round((time.perf_counter() - started) * 1_000)
                self.repository.save_checkpoint(
                    sid,
                    last_window_end=window_end.isoformat(),
                    last_success_at=observed_at.isoformat(),
                    status="SUCCESS",
                    item_count=len(messages),
                    elapsed_ms=elapsed_ms,
                    detail=f"purged={purged}",
                )
                return {
                    "sid": sid,
                    "window_start": window_start.isoformat(),
                    "window_end": window_end.isoformat(),
                    "fetched": len(messages),
                    "upserted": stored["upserted"],
                    "incidents": stored["incidents"],
                    "purged": purged,
                    "elapsed_ms": elapsed_ms,
                }
            except Exception as exc:
                elapsed_ms = round((time.perf_counter() - started) * 1_000)
                self.repository.save_checkpoint(
                    sid,
                    last_window_end=checkpoint.get("last_window_end") if checkpoint else None,
                    last_success_at=checkpoint.get("last_success_at") if checkpoint else None,
                    status="FAILED",
                    item_count=0,
                    elapsed_ms=elapsed_ms,
                    detail=str(exc)[:1_000],
                )
                raise


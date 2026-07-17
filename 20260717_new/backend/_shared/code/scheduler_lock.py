from __future__ import annotations

from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from typing import Iterator

from app.shared_20260716.database import feature_connection


class JobAlreadyRunning(RuntimeError):
    pass


def init_lock_schema() -> None:
    with feature_connection() as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS nf_job_lock (
                job_key TEXT PRIMARY KEY,
                owner TEXT NOT NULL,
                expires_at TEXT NOT NULL
            )
            """
        )


@contextmanager
def database_job_lock(
    job_key: str,
    owner: str,
    *,
    ttl_seconds: int = 240,
) -> Iterator[None]:
    """다중 프로세스에서도 같은 SID 수집이 겹치지 않도록 DB로 잠근다."""

    now = datetime.now(UTC)
    expires_at = now + timedelta(seconds=ttl_seconds)
    with feature_connection(immediate=True) as db:
        db.execute("DELETE FROM nf_job_lock WHERE expires_at <= ?", (now.isoformat(),))
        try:
            db.execute(
                "INSERT INTO nf_job_lock(job_key, owner, expires_at) VALUES (?, ?, ?)",
                (job_key, owner, expires_at.isoformat()),
            )
        except Exception as exc:
            raise JobAlreadyRunning(f"이미 실행 중인 작업입니다: {job_key}") from exc

    try:
        yield
    finally:
        with feature_connection() as db:
            db.execute(
                "DELETE FROM nf_job_lock WHERE job_key = ? AND owner = ?",
                (job_key, owner),
            )


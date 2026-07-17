from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from typing import Iterator

from app.database import database_path


@contextmanager
def feature_connection(*, immediate: bool = False) -> Iterator[sqlite3.Connection]:
    """신규 수집기의 짧은 SQLite 트랜잭션을 위한 연결을 생성한다.

    WAL과 busy timeout은 5분 수집기와 조회 API가 동시에 동작할 때의
    불필요한 ``database is locked`` 오류를 줄인다.
    """

    path = database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=30)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    db.execute("PRAGMA journal_mode = WAL")
    db.execute("PRAGMA synchronous = NORMAL")
    db.execute("PRAGMA busy_timeout = 30000")
    if immediate:
        db.execute("BEGIN IMMEDIATE")
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


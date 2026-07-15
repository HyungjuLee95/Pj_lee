from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from app.core.config import settings


def database_path() -> Path:
    prefix = "sqlite:///"
    if not settings.database_url.startswith(prefix):
        raise ValueError("Only sqlite:/// DATABASE_URL is supported by the local repository layer")
    return Path(settings.database_url.removeprefix(prefix)).resolve()


@contextmanager
def connection() -> Iterator[sqlite3.Connection]:
    path = database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def init_database() -> None:
    from app.repositories.interface_repository import InterfaceRepository
    from app.repositories.user_repository import UserRepository
    from app.repositories.workspace_repository import WorkspaceRepository

    UserRepository().init_schema()
    InterfaceRepository().init_schema()
    WorkspaceRepository().init_schema()

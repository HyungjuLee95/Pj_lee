from __future__ import annotations

import shutil
from datetime import datetime, timedelta
from pathlib import Path

from app.core.config import settings
from app.database import database_path


def backup_database(source: str | None = None) -> Path | None:
    source_path = Path(source).resolve() if source else database_path()
    if not source_path.exists():
        return None
    backup_dir = Path(settings.backup_dir)
    backup_dir.mkdir(parents=True, exist_ok=True)
    target = backup_dir / f"po_pulse_backup_{datetime.now():%Y%m%d}.db"
    shutil.copy2(source_path, target)

    cutoff = datetime.now() - timedelta(days=3)
    for candidate in backup_dir.glob("po_pulse_backup_*.db"):
        if datetime.fromtimestamp(candidate.stat().st_mtime) < cutoff:
            candidate.unlink()
    return target

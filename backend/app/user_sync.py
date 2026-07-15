from __future__ import annotations

from datetime import datetime, timezone

from app.core.config import settings
from app.repositories.user_repository import UserRepository


def sync_users_job(source_users: list[dict] | None = None) -> dict:
    """Normalize and upsert identities from the internal user source."""
    if source_users is None:
        if not settings.demo_mode:
            raise NotImplementedError("Connect the internal user source in app/user_sync.py")
        source_users = [
            {"username": "admin", "role": "ADMIN", "active": True},
            {"username": "operator", "role": "USER", "active": True},
        ]
    count = UserRepository().upsert_identities(source_users)
    return {
        "success": True,
        "count": count,
        "synced_at": datetime.now(timezone.utc).isoformat(),
    }

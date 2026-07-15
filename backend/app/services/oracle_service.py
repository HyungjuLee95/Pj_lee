from datetime import datetime, timezone

from app.core.config import settings
from app.repositories.interface_repository import InterfaceRepository


class OracleService:
    def interfaces(self, if_ids: str | None) -> dict:
        requested = [value.strip() for value in (if_ids or "HRD00409").split(",") if value.strip()]
        if not settings.demo_mode:
            rows = InterfaceRepository().list_interfaces(requested)
            return {
                "data": rows,
                "last_sync_time": max((row["synced_at"] for row in rows), default=None),
            }
        return {
            "data": [{"if_id": value, "status": "SYNCED"} for value in requested],
            "last_sync_time": datetime.now(timezone.utc).isoformat(),
        }

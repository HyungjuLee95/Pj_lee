from datetime import datetime, timezone


class OracleService:
    def interfaces(self, if_ids: str | None) -> dict:
        requested = [value.strip() for value in (if_ids or "HRD00409").split(",") if value.strip()]
        return {
            "data": [{"if_id": value, "status": "SYNCED"} for value in requested],
            "last_sync_time": datetime.now(timezone.utc).isoformat(),
        }

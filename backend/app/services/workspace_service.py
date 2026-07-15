from datetime import datetime, timezone


class WorkspaceService:
    def update_event(self, workspace_id: int, transfer_date: datetime | None) -> dict:
        return {
            "id": workspace_id,
            "status": "TRANSFERRED" if transfer_date else "READY",
            "transfer_date": (transfer_date or datetime.now(timezone.utc)).isoformat(),
        }

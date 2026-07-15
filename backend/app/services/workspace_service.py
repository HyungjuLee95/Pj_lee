from datetime import datetime, timezone

from app.repositories.workspace_repository import WorkspaceRepository


class WorkspaceService:
    def update_event(self, workspace_id: int, transfer_date: datetime | None) -> dict:
        status = "TRANSFERRED" if transfer_date else "READY"
        value = (transfer_date or datetime.now(timezone.utc)).isoformat()
        return WorkspaceRepository().upsert_event(workspace_id, status, value)

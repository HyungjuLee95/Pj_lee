from fastapi import APIRouter

from app.schemas.workspace import WorkspaceEventRequest
from app.services.workspace_service import WorkspaceService


router = APIRouter(prefix="/api/workspaces", tags=["Workspace"])


@router.put("/{workspace_id}/event")
def update_event(workspace_id: int, payload: WorkspaceEventRequest) -> dict:
    return WorkspaceService().update_event(workspace_id, payload.transfer_date)

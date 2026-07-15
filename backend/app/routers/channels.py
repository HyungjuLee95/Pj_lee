from fastapi import APIRouter

from app.schemas.channel import ChannelControlRequest
from app.services.sap_channel_service import SapChannelService


router = APIRouter(prefix="/api/sap-po", tags=["SAP PO Channel"])


@router.get("/channels/inventory")
def inventory(sid: str | None = None, component_id: str | None = None) -> dict:
    return {"success": True, "data": SapChannelService().inventory(sid, component_id)}


@router.get("/channels/detail")
def detail(sid: str, component_id: str, channel_id: str) -> dict:
    data = SapChannelService().detail(sid, component_id, channel_id)
    return {"success": data is not None, "data": data}


@router.post("/channels/control")
def control(payload: ChannelControlRequest) -> dict:
    return {"success": True, "results": SapChannelService().control(payload)}

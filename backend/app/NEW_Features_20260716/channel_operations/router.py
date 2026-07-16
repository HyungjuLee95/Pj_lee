from __future__ import annotations

from fastapi import APIRouter

from app.shared_20260716.response import ok


router = APIRouter(prefix="/channel-operations", tags=["NEW - Channel Operations"])


@router.get("/capabilities")
def capabilities():
    return ok({
        "inventory": {"implemented_by": "existing", "endpoint": "/api/sap-po/channels/inventory", "live": False},
        "detail": {"implemented_by": "existing", "endpoint": "/api/sap-po/channels/detail", "live": False},
        "start_stop": {"implemented_by": "existing", "endpoint": "/api/sap-po/channels/control", "live": False},
        "runtime_contract": "ChannelAdminServlet: action=status|start|stop",
        "note": "현재 기존 서비스는 Demo 구현이며 내부망에서 ChannelAdminServlet live adapter 연결이 필요합니다.",
        "external_control_switch": "NWA 수동 작업 - 공개 전환 API로 가정하지 않음",
    })

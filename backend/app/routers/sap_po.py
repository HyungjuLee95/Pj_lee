from io import BytesIO

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse

from app.schemas.channel import ChannelControlRequest
from app.schemas.hrd import TestMessageRequest
from app.services.sap_audit_service import SapAuditService
from app.services.sap_cc_service import SapChannelService
from app.services.sap_hrd_excel_service import SapHrdExcelService
from app.services.sap_hrd_service import SapHrdService
from app.services.sap_hrd_test_service import SapHrdTestService


router = APIRouter(prefix="/api/sap-po", tags=["SAP PO"])


@router.get("/channels/inventory")
def channel_inventory(sid: str | None = None, component_id: str | None = None) -> dict:
    return {"success": True, "data": SapChannelService().inventory(sid, component_id)}


@router.get("/channels/detail")
def channel_detail(sid: str, component_id: str, channel_id: str) -> dict:
    data = SapChannelService().detail(sid, component_id, channel_id)
    return {"success": data is not None, "data": data}


@router.post("/channels/control")
def channel_control(payload: ChannelControlRequest) -> dict:
    return {"success": True, "results": SapChannelService().control(payload)}


def _search_hrd(
    sid: str, company_codes: list[str], table_names: list[str], search_ifid: str | None
) -> list[dict]:
    return SapHrdService().get_hrd_interface_list(
        sid=sid,
        company_codes=company_codes,
        table_names=table_names,
        search_ifid=search_ifid,
    )


@router.get("/hrd-interfaces")
def hrd_interfaces(
    sid: str,
    company_codes: list[str] = Query(default=[]),
    table_names: list[str] = Query(default=[]),
    search_ifid: str | None = None,
) -> dict:
    return {"success": True, "data": _search_hrd(sid, company_codes, table_names, search_ifid)}


@router.get("/hrd-interfaces/excel")
def hrd_interfaces_excel(
    sid: str,
    company_codes: list[str] = Query(default=[]),
    table_names: list[str] = Query(default=[]),
    search_ifid: str | None = None,
) -> StreamingResponse:
    content = SapHrdExcelService().generate_excel(
        _search_hrd(sid, company_codes, table_names, search_ifid)
    )
    return StreamingResponse(
        BytesIO(content),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="hrd_interfaces.xlsx"'},
    )


@router.post("/send-test-message")
def send_test_message(payload: TestMessageRequest) -> dict:
    return SapHrdTestService().execute_test(payload.if_id, payload.server, payload.sid)


@router.get("/audit-logs")
def audit_logs(message_id: str, sid: str = "PMP") -> dict:
    try:
        return {"success": True, "data": SapAuditService().get_audit_log(message_id, sid)}
    except PermissionError as exc:
        raise HTTPException(status_code=401, detail={"auth_error": True}) from exc

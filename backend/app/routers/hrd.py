from io import BytesIO

from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse

from app.schemas.hrd import TestMessageRequest
from app.services.sap_hrd_excel_service import SapHrdExcelService
from app.services.sap_hrd_service import SapHrdService
from app.services.sap_hrd_test_service import SapHrdTestService


router = APIRouter(prefix="/api/sap-po", tags=["HRD"])


def _search(
    sid: str,
    company_codes: list[str],
    table_names: list[str],
    search_ifid: str | None,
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
    return {"success": True, "data": _search(sid, company_codes, table_names, search_ifid)}


@router.get("/hrd-interfaces/excel")
def hrd_interfaces_excel(
    sid: str,
    company_codes: list[str] = Query(default=[]),
    table_names: list[str] = Query(default=[]),
    search_ifid: str | None = None,
) -> StreamingResponse:
    data = _search(sid, company_codes, table_names, search_ifid)
    content = SapHrdExcelService().generate_excel(data)
    return StreamingResponse(
        BytesIO(content),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="hrd_interfaces.xlsx"'},
    )


@router.post("/send-test-message")
def send_test_message(payload: TestMessageRequest) -> dict:
    return SapHrdTestService().execute_test(payload.if_id, payload.server, payload.sid)

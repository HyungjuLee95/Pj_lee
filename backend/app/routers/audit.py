from fastapi import APIRouter, HTTPException

from app.services.sap_audit_service import SapAuditService


router = APIRouter(prefix="/api/sap-po", tags=["Audit"])


@router.get("/audit-logs")
def audit_logs(message_id: str, sid: str = "PMP") -> dict:
    try:
        return {"success": True, "data": SapAuditService().get_audit_log(message_id, sid)}
    except PermissionError as exc:
        raise HTTPException(status_code=401, detail={"auth_error": True}) from exc

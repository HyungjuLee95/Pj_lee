from fastapi import APIRouter

from app.services.oracle_service import OracleService


router = APIRouter(prefix="/api/oracle", tags=["Oracle"])


@router.get("/interfaces")
def interfaces(if_ids: str | None = None) -> dict:
    return OracleService().interfaces(if_ids)

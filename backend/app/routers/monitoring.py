from fastapi import APIRouter

from app.services.monitoring_service import MonitoringService


router = APIRouter(prefix="/api/monitor", tags=["Monitoring"])


@router.get("/summary")
def summary() -> dict:
    return {"success": True, "data": MonitoringService().summary()}

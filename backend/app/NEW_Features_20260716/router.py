from __future__ import annotations

from fastapi import APIRouter

from app.NEW_Features_20260716.channel_operations.router import router as channel_router
from app.NEW_Features_20260716.error_analysis.router import router as error_router
from app.NEW_Features_20260716.incident_history.router import router as incident_router
from app.NEW_Features_20260716.interface_inventory.router import router as interface_router
from app.NEW_Features_20260716.message_collector.router import router as collector_router
from app.NEW_Features_20260716.monitoring_dashboard.router import router as dashboard_router
from app.NEW_Features_20260716.namespace_inventory.router import router as namespace_router
from app.NEW_Features_20260716.performance_analysis.router import router as performance_router
from app.NEW_Features_20260716.system_registry.router import router as registry_router
from app.NEW_Features_20260716.system_topology.router import router as topology_router


router = APIRouter(prefix="/api/new-features")
for child in (
    registry_router,
    namespace_router,
    interface_router,
    topology_router,
    collector_router,
    dashboard_router,
    performance_router,
    incident_router,
    error_router,
    channel_router,
):
    router.include_router(child)


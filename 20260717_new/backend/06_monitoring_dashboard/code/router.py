from __future__ import annotations

from fastapi import APIRouter, Query

from app.NEW_Features_20260716.repository import NewFeatureRepository
from app.shared_20260716.response import ok


router = APIRouter(prefix="/dashboard", tags=["NEW - Monitoring Dashboard"])


@router.get("/summary")
def summary(
    sid: str | None = Query(default=None),
    system_group: str | None = Query(default=None),
    module: str | None = Query(default=None),
    hours: int = Query(default=24, ge=1, le=168),
):
    return ok(NewFeatureRepository().dashboard_summary(
        sid=sid, system_group=system_group, module=module, hours=hours
    ))


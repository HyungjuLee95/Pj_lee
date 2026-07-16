from __future__ import annotations

from fastapi import APIRouter, Query

from app.NEW_Features_20260716.repository import NewFeatureRepository
from app.shared_20260716.response import ok


router = APIRouter(prefix="/performance", tags=["NEW - Performance Analysis"])


@router.get("/interfaces")
def interface_performance(
    sid: str | None = Query(default=None),
    interface_name: str | None = Query(default=None, max_length=200),
    system_code: str | None = Query(default=None, pattern=r"^[A-Za-z]{2}\d{4}$"),
    hours: int = Query(default=24, ge=1, le=168),
    limit: int = Query(default=200, ge=1, le=2_000),
):
    rows = NewFeatureRepository().interface_performance(
        sid=sid, interface_name=interface_name, system_code=system_code,
        hours=hours, limit=limit,
    )
    return ok(rows, meta={"count": len(rows), "hours": hours})


@router.get("/hourly")
def hourly(
    sid: str | None = Query(default=None),
    interface_name: str | None = Query(default=None),
    system_code: str | None = Query(default=None, pattern=r"^[A-Za-z]{2}\d{4}$"),
    hours: int = Query(default=24, ge=1, le=168),
):
    repository = NewFeatureRepository()
    hourly_rows = repository.hourly_performance(
        sid=sid, interface_name=interface_name, system_code=system_code, hours=hours
    )
    interfaces = repository.interface_performance(
        sid=sid, interface_name=interface_name, system_code=system_code,
        hours=hours, limit=2_000,
    )
    return ok({"hourly": hourly_rows, "matched_interfaces": interfaces})

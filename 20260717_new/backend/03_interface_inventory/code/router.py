from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Query

from app.NEW_Features_20260716.repository import NewFeatureRepository
from app.shared_20260716.response import ok


router = APIRouter(prefix="/interfaces", tags=["NEW - Interface Inventory"])


@router.get("")
def list_interfaces(
    sid: str | None = Query(default=None),
    system_code: str | None = Query(default=None, pattern=r"^[A-Za-z]{2}\d{4}$"),
    module: str | None = Query(default=None),
    q: str | None = Query(default=None, max_length=200),
    direction: Literal["source", "target", "both"] = "both",
    limit: int = Query(default=200, ge=1, le=2_000),
):
    rows = NewFeatureRepository().list_interfaces(
        sid=sid, system_code=system_code, module=module, query=q,
        direction=direction, limit=limit,
    )
    return ok(rows, meta={"count": len(rows), "limit": limit})


@router.get("/system-summary")
def system_summary(
    sid: str | None = Query(default=None),
    system_code: str | None = Query(default=None, pattern=r"^[A-Za-z]{2}\d{4}$"),
):
    return ok(NewFeatureRepository().system_summary(sid=sid, system_code=system_code))


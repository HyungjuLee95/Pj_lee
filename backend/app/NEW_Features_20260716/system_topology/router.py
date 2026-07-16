from __future__ import annotations

from fastapi import APIRouter, Query

from app.NEW_Features_20260716.repository import NewFeatureRepository
from app.shared_20260716.response import ok


router = APIRouter(prefix="/topology", tags=["NEW - System Topology"])


@router.get("")
def topology(
    sid: str | None = Query(default=None),
    system_code: str | None = Query(default=None, pattern=r"^[A-Za-z]{2}\d{4}$"),
):
    return ok(NewFeatureRepository().topology(sid=sid, system_code=system_code))


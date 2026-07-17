from __future__ import annotations

from fastapi import APIRouter, Query

from app.NEW_Features_20260716.repository import NewFeatureRepository
from app.shared_20260716.response import ok


router = APIRouter(prefix="/errors", tags=["NEW - Error Analysis"])


@router.get("/groups")
def groups(
    sid: str | None = Query(default=None),
    hours: int = Query(default=48, ge=1, le=720),
    limit: int = Query(default=100, ge=1, le=500),
):
    return ok(NewFeatureRepository().error_groups(sid=sid, hours=hours, limit=limit))


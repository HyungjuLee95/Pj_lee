from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from app.NEW_Features_20260716.repository import NewFeatureRepository
from app.shared_20260716.response import ok


router = APIRouter(prefix="/incidents", tags=["NEW - Incident History"])


@router.get("")
def incidents(
    sid: str | None = Query(default=None),
    incident_type: str | None = Query(default=None, pattern=r"^(ERROR|LONG_RUNNING)$"),
    interface_name: str | None = Query(default=None, max_length=200),
    resolved: bool | None = Query(default=None),
    limit: int = Query(default=200, ge=1, le=2_000),
):
    rows = NewFeatureRepository().incidents(
        sid=sid, incident_type=incident_type, interface_name=interface_name,
        resolved=resolved, limit=limit,
    )
    return ok(rows, meta={"count": len(rows)})


@router.patch("/{incident_key:path}/resolve")
def resolve_incident(incident_key: str):
    if not NewFeatureRepository().resolve_incident(incident_key):
        raise HTTPException(status_code=404, detail="incident not found")
    return ok({"incident_key": incident_key, "resolved": True})

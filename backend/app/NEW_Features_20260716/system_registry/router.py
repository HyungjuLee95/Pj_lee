from __future__ import annotations

from fastapi import APIRouter, Query
from pydantic import BaseModel, Field

from app.NEW_Features_20260716.repository import NewFeatureRepository
from app.shared_20260716.response import ok


router = APIRouter(prefix="/registry", tags=["NEW - System Registry"])


class RegistryUpsert(BaseModel):
    sid: str = Field(min_length=2, max_length=10)
    system_code: str = Field(pattern=r"^[A-Za-z]{2}\d{4}$")
    system_name: str = Field(min_length=1, max_length=100)
    system_group: str = Field(min_length=1, max_length=50)
    module_name: str = Field(min_length=1, max_length=80)
    enabled: bool = True


@router.get("/systems")
def list_systems(
    sid: str | None = Query(default=None),
    system_group: str | None = Query(default=None),
):
    rows = NewFeatureRepository().list_registry(sid, system_group)
    return ok(rows, meta={"count": len(rows)})


@router.put("/systems")
def upsert_system(payload: RegistryUpsert):
    return ok(NewFeatureRepository().upsert_registry(payload.model_dump()))


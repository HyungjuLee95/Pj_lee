from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.NEW_Features_20260716.message_collector.service import MessageCollectorService
from app.NEW_Features_20260716.repository import NewFeatureRepository
from app.shared_20260716.response import ok


router = APIRouter(prefix="/collector", tags=["NEW - Message Collector"])


class CollectRequest(BaseModel):
    sids: list[str] = Field(default_factory=lambda: ["POP", "PMP", "PEP", "PDP"], min_length=1, max_length=10)


@router.post("/run")
def run_collector(payload: CollectRequest):
    service = MessageCollectorService()
    # 의도적으로 순차 실행한다. 운영 PO에 네 SID 요청이 동시에 몰리는 것을 막는다.
    results = [service.collect_once(sid) for sid in dict.fromkeys(payload.sids)]
    return ok(results, meta={"execution": "sequential"})


@router.get("/status")
def collector_status():
    return ok(NewFeatureRepository().list_checkpoints())


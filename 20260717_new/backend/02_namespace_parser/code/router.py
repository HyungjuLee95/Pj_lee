from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.NEW_Features_20260716.namespace_parser import parse_namespace
from app.shared_20260716.response import ok


router = APIRouter(prefix="/namespaces", tags=["NEW - Namespace Parser"])


class NamespaceRequest(BaseModel):
    namespace: str = Field(min_length=1, max_length=2_000)


@router.post("/parse")
def parse(payload: NamespaceRequest):
    return ok(parse_namespace(payload.namespace).to_dict())


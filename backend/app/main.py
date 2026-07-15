from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


app = FastAPI(
    title="PO Pulse API",
    version="6.0.0",
    description="SAP PO monitoring, channel control, HRD, Audit and sync API",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


CHANNELS = [
    {
        "id": 1,
        "component_id": "H00164_P",
        "channel_id": "JDBC_Sender_DIST_HRD00409",
        "sid": "PMP",
        "direction": "Sender",
        "status": "Running",
        "latency_ms": 42,
    },
    {
        "id": 2,
        "component_id": "H00164_P",
        "channel_id": "REST_Receiver_EMPLOYEE_SYNC",
        "sid": "PMP",
        "direction": "Receiver",
        "status": "Running",
        "latency_ms": 61,
    },
    {
        "id": 3,
        "component_id": "H00218_Q",
        "channel_id": "SOAP_Sender_ORACLE_IFS",
        "sid": "POQ",
        "direction": "Sender",
        "status": "Error",
        "latency_ms": None,
    },
]


class ChannelTarget(BaseModel):
    component_id: str
    channel_id: str


class ChannelControlRequest(BaseModel):
    sid: str
    action: Literal["START", "STOP"]
    channels: list[ChannelTarget] = Field(min_length=1)


class TestMessageRequest(BaseModel):
    if_id: str
    server: str
    sid: str


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "timestamp": datetime.now(timezone.utc).isoformat()}


@app.get("/api/monitor/summary")
def monitor_summary() -> dict:
    return {
        "success": True,
        "data": {
            "channels": {"total": 248, "running": 242, "stopped": 5, "error": 1},
            "messages_today": 18_429,
            "error_messages": 27,
            "average_latency_ms": 124,
            "last_updated": datetime.now(timezone.utc).isoformat(),
        },
    }


@app.get("/api/sap-po/channels/inventory")
def channel_inventory(sid: str | None = None, component_id: str | None = None) -> dict:
    data = [
        channel
        for channel in CHANNELS
        if (not sid or channel["sid"] == sid)
        and (not component_id or channel["component_id"] == component_id)
    ]
    return {"success": True, "data": data}


@app.get("/api/sap-po/channels/detail")
def channel_detail(sid: str, component_id: str, channel_id: str) -> dict:
    channel = next(
        (
            item
            for item in CHANNELS
            if item["sid"] == sid
            and item["component_id"] == component_id
            and item["channel_id"] == channel_id
        ),
        None,
    )
    return {"success": channel is not None, "data": channel}


@app.post("/api/sap-po/channels/control")
def channel_control(payload: ChannelControlRequest) -> dict:
    status = "Running" if payload.action == "START" else "Stopped"
    results = []
    for target in payload.channels:
        for channel in CHANNELS:
            if (
                channel["sid"] == payload.sid
                and channel["component_id"] == target.component_id
                and channel["channel_id"] == target.channel_id
            ):
                channel["status"] = status
        results.append({**target.model_dump(), "success": True, "status": status})
    return {"success": True, "results": results}


@app.get("/api/sap-po/hrd-interfaces")
def hrd_interfaces(
    sid: str,
    company_codes: list[str] = Query(default=[]),
    table_names: list[str] = Query(default=[]),
    search_ifid: str | None = None,
) -> dict:
    item = {
        "if_id": "HRD00409",
        "dist_if_id": "JDBC4_Receiver_DIST_HRD00409",
        "table_name": "MDM_IF_FA",
        "batch_tm": "02:00",
        "company_cd": ["1000", "2000", "3000"],
        "sid": sid,
        "match_type": "EXTERNAL",
    }
    matches = not search_ifid or search_ifid.lower() in item["if_id"].lower()
    return {"success": True, "data": [item] if matches else []}


@app.post("/api/sap-po/send-test-message")
def send_test_message(payload: TestMessageRequest) -> dict:
    return {
        "success": True,
        "message": "전송 성공 (Response Code: 200)",
        "if_id": payload.if_id,
        "sid": payload.sid,
    }


@app.get("/api/sap-po/audit-logs")
def audit_logs(message_id: str, sid: str = "PMP") -> dict:
    return {
        "success": True,
        "data": [
            {
                "audit_status": "SUCCESS",
                "audit_date": datetime.now(timezone.utc).isoformat(),
                "audit_text": "Message processed successfully",
                "message_id": message_id,
                "sid": sid,
            }
        ],
    }


@app.get("/api/oracle/interfaces")
def oracle_interfaces() -> dict:
    return {
        "data": [{"if_id": "HRD00409", "status": "SYNCED"}],
        "last_sync_time": datetime.now(timezone.utc).isoformat(),
    }

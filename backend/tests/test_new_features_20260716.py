from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path

from fastapi.testclient import TestClient

from app.NEW_Features_20260716.bootstrap import init_new_features
from app.NEW_Features_20260716.error_signature import normalize_error
from app.NEW_Features_20260716.namespace_parser import parse_namespace
from app.NEW_Features_20260716.repository import NewFeatureRepository
from app.core.config import settings
from app.main import app
from app.new_integrations_20260716.message_contract import NormalizedMessage
from app.shared_20260716.database import feature_connection


def prepare_database(tmp_path: Path, monkeypatch) -> NewFeatureRepository:
    monkeypatch.setattr(settings, "database_url", f"sqlite:///{(tmp_path / 'new-features.db').as_posix()}")
    monkeypatch.setattr(settings, "demo_mode", True)
    init_new_features()
    return NewFeatureRepository()


def test_namespace_parser_uses_last_two_system_codes() -> None:
    parsed = parse_namespace("http://company/legacy/HQ9999/HQ0001/HQ0164")
    assert parsed.source_system == "HQ0001"
    assert parsed.target_system == "HQ0164"
    assert parsed.status == "WARNING"
    assert parse_namespace("http://company/no-code").status == "UNRESOLVED"


def test_system_summary_counts_source_target_and_union(tmp_path: Path, monkeypatch) -> None:
    repository = prepare_database(tmp_path, monkeypatch)
    summary = repository.system_summary(system_code="HQ0001")
    assert summary[0]["total_count"] == 9
    assert summary[0]["source_count"] == 5
    assert summary[0]["target_count"] == 4


def test_message_upsert_is_idempotent_and_incident_is_permanent(tmp_path: Path, monkeypatch) -> None:
    repository = prepare_database(tmp_path, monkeypatch)
    now = datetime(2026, 7, 16, 4, 0, tzinfo=UTC)
    message = NormalizedMessage(
        sid="POP",
        message_id="same-message",
        interface_name="IF_POP_ERP_ORDER",
        namespace="http://company/interfaces/HQ1001/HQ0001",
        source_system="HQ1001",
        target_system="HQ0001",
        module_name="POP",
        status="PROCESSING",
        start_time=now - timedelta(minutes=35),
        end_time=None,
        size_bytes=1_024,
    )
    repository.store_messages([message], observed_at=now, long_running_minutes=30)
    repository.store_messages([message], observed_at=now, long_running_minutes=30)

    with feature_connection() as db:
        assert db.execute("SELECT COUNT(*) FROM nf_message_recent WHERE message_id='same-message'").fetchone()[0] == 1
        assert db.execute("SELECT COUNT(*) FROM nf_incident_history WHERE message_id='same-message'").fetchone()[0] == 1
        metric = db.execute("SELECT total_count FROM nf_metric_5m WHERE interface_name='IF_POP_ERP_ORDER' AND bucket_start LIKE '2026-07-16T03:25:%'").fetchone()
        assert metric[0] == 1


def test_error_signature_removes_variable_ids() -> None:
    first = normalize_error("HTTP 500 at https://a.local/item/123 message 987654")
    second = normalize_error("HTTP 404 at https://b.local/item/456 message 123456")
    assert first == second


def test_new_feature_api_contracts(tmp_path: Path, monkeypatch) -> None:
    prepare_database(tmp_path, monkeypatch)
    with TestClient(app) as client:
        parsed = client.post(
            "/api/new-features/namespaces/parse",
            json={"namespace": "http://company/interfaces/HQ0001/HQ0164"},
        )
        assert parsed.status_code == 200
        assert parsed.json()["data"]["target_system"] == "HQ0164"

        dashboard = client.get("/api/new-features/dashboard/summary", params={"hours": 24})
        assert dashboard.status_code == 200
        assert dashboard.json()["data"]["totals"]["total"] > 0

        interfaces = client.get(
            "/api/new-features/interfaces",
            params={"system_code": "HQ0001", "direction": "source"},
        )
        assert interfaces.status_code == 200
        assert all(row["source_system"] == "HQ0001" for row in interfaces.json()["data"])

        collection = client.post("/api/new-features/collector/run", json={"sids": ["POP"]})
        assert collection.status_code == 200
        assert collection.json()["data"][0]["fetched"] > 0

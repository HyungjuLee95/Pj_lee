from __future__ import annotations

import json
import platform
import tempfile
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

from app.NEW_Features_20260716.namespace_parser import parse_namespace
from app.NEW_Features_20260716.repository import NewFeatureRepository
from app.core.config import settings
from app.new_integrations_20260716.message_contract import NormalizedMessage
from app.shared_20260716.scheduler_lock import init_lock_schema


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="po-pulse-benchmark-") as directory:
        settings.database_url = f"sqlite:///{(Path(directory) / 'benchmark.db').as_posix()}"
        repository = NewFeatureRepository()
        init_lock_schema()
        repository.init_schema()
        repository.seed_reference_data()

        namespace_started = time.perf_counter()
        for _ in range(100_000):
            parse_namespace("http://company/interfaces/HQ0001/HQ0164")
        namespace_ms = round((time.perf_counter() - namespace_started) * 1_000)

        now = datetime.now(UTC).replace(second=0, microsecond=0)
        messages = [
            NormalizedMessage(
                sid=("POP", "PMP", "PEP", "PDP")[index % 4],
                message_id=f"benchmark-{index}",
                interface_name=f"IF_BENCHMARK_{index % 100:03d}",
                namespace="http://company/interfaces/HQ0001/HQ0164",
                source_system="HQ0001",
                target_system="HQ0164",
                module_name=("ERP-MM", "GMDM-MATERIAL", "POP", "PMP")[index % 4],
                status="ERROR" if index % 997 == 0 else "SUCCESS",
                start_time=now - timedelta(seconds=index % 300),
                end_time=now - timedelta(seconds=index % 300) + timedelta(milliseconds=800 + index % 4_000),
                size_bytes=20_000 + index % 2_000_000,
                error_text="HTTP 500 target timeout 12345" if index % 997 == 0 else None,
            )
            for index in range(100_000)
        ]
        store_started = time.perf_counter()
        stored = repository.store_messages(messages, observed_at=now, long_running_minutes=30)
        store_ms = round((time.perf_counter() - store_started) * 1_000)

        query_started = time.perf_counter()
        for _ in range(100):
            repository.interface_performance(
                sid=None, interface_name="IF_BENCHMARK", system_code="HQ0001", hours=24
            )
        query_ms = round((time.perf_counter() - query_started) * 1_000)

        print(json.dumps({
            "python": platform.python_version(),
            "namespace_parse_100k_ms": namespace_ms,
            "sqlite_upsert_and_aggregate_100k_ms": store_ms,
            "interface_performance_query_100x_ms": query_ms,
            "stored": stored,
            "note": "로컬 구조 검증 수치이며 SAP PO 응답시간/부하는 포함하지 않음",
        }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()


# Database Schema와 보관 정책

## 데이터 계층

| Table | 용도 | 기본 보관 |
|---|---|---|
| `nf_system_registry` | ERP/GMDM/업무 시스템·모듈 정의 | 영구 |
| `nf_interface_inventory` | SID별 I/F와 Source/Target | 최신 Snapshot |
| `nf_message_recent` | Message Metadata Raw | 48시간 |
| `nf_metric_5m` | 5분 집계 | 영구 또는 회사 정책 |
| `nf_incident_history` | 오류·30분 이상 메시지 | 영구 |
| `nf_collector_checkpoint` | SID Watermark/상태 | 최신 상태 |
| `nf_job_lock` | 중복 수집 방지 | 작업 종료 시 삭제 |

Payload, 복호화 Password, Authorization Header는 저장하지 않습니다.

## Raw Metadata

Primary Key:

```text
(sid, message_id)
```

보관 필드:

```text
SID, Message ID, I/F, Namespace, Source, Target, Module,
Status, Start/End, Duration, Size, Channel, Error Text, Collected At
```

5분 수집마다 48시간보다 오래된 행을 최대 10,000건씩 나눠 삭제합니다. 큰 Delete 한 번으로 DB와 화면을 막지 않기 위한 정책입니다.

## 5분 Aggregate

Primary Key:

```text
(sid, bucket_start, source_system, target_system, module_name, interface_name)
```

Overlap 재수집으로 합계가 중복되지 않도록 영향받은 `SID + Bucket`을 삭제하고 Raw에서 다시 계산합니다. 전체 Aggregate를 매번 재계산하지 않습니다.

합계 필드:

```text
total/success/error/processing
total_size_bytes/sized_count/max_size_bytes
total_duration_ms/completed_count/max_duration_ms
```

평균은 조회 시 `total / count`로 계산합니다. 평균의 평균을 저장하지 않아 집계 단계가 바뀌어도 정확도를 유지합니다.

## Incident History

Key:

```text
ERROR:<SID>:<MESSAGE_ID>
LONG_RUNNING:<SID>:<MESSAGE_ID>
```

같은 메시지를 overlap으로 다시 봐도 한 행만 유지하며 `last_seen_at`, `age_seconds`를 갱신합니다. Long-running 메시지가 완료되면 `resolved_at`을 자동 기록합니다. 오류는 운영자가 REST `PATCH .../resolve`로 확인 처리할 수 있습니다. 확인 후에도 삭제하지 않습니다.

## 50만~100만 건/일 권장 DB

현재 코드는 복사 즉시 실행되도록 SQLite Repository를 제공합니다. 예상 Raw 1~2백만 행/48시간은 단일 프로세스 Prototype에서 검증 가능하지만, 운영 장기 사용은 다음 조건을 평가합니다.

- Oracle/PostgreSQL 일자 Partition
- `start_time`, `sid + start_time`, `interface + status` Index
- Aggregate/Incident 별도 Tablespace
- Raw Partition Drop 방식 Retention
- 5분 Batch Insert/MERGE
- Read Replica 또는 Dashboard 집계 DB

사내 Oracle로 이식할 때 Service/Router가 SQL을 직접 사용하지 않도록 `NewFeatureRepository`를 Protocol과 `SqliteNewFeatureRepository`, `OracleNewFeatureRepository`로 분리합니다.

Oracle MERGE 핵심 예:

```sql
MERGE INTO NF_MESSAGE_RECENT t
USING (SELECT :sid sid, :message_id message_id FROM dual) s
ON (t.sid = s.sid AND t.message_id = s.message_id)
WHEN MATCHED THEN UPDATE SET
  t.status = :status,
  t.end_time = :end_time,
  t.duration_ms = :duration_ms,
  t.collected_at = :collected_at
WHEN NOT MATCHED THEN INSERT (
  sid, message_id, interface_name, namespace, status, start_time, collected_at
) VALUES (
  :sid, :message_id, :interface_name, :namespace, :status, :start_time, :collected_at
)
```

운영에서는 `executemany`/array binding을 사용하고 행별 Commit을 금지합니다.

## Backup

기존 `backup_scheduler.py`는 SQLite 파일 Backup입니다. Oracle 이식 후에는 이 파일 Copy를 Backup으로 간주하지 말고 사내 RMAN/Data Pump/DB Backup 정책을 따릅니다. Incident 영구 보관은 Backup/복구 테스트 범위에 반드시 포함합니다.


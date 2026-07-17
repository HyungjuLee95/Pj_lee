# Backend 공통 저장·응답 계층

## 코드와 목적지

| 스냅샷 | 목적지 | 역할 |
|---|---|---|
| `code/database.py` | `app/shared_20260716/database.py` | SQLite WAL, Timeout, Transaction |
| `code/response.py` | `app/shared_20260716/response.py` | REST Envelope |
| `code/scheduler_lock.py` | `app/shared_20260716/scheduler_lock.py` | Job 중복 실행 방지 |
| `code/repository.py` | `app/NEW_Features_20260716/repository.py` | Domain Schema/Query/Aggregate |

## 생성 Table

```text
nf_system_registry
nf_interface_inventory
nf_message_recent
nf_metric_5m
nf_incident_history
nf_collector_checkpoint
nf_job_lock
```

## 보관 정책

- `nf_message_recent`: 기본 48시간
- `nf_metric_5m`: 영구 또는 회사 정책
- `nf_incident_history`: 영구
- Payload/Password: 저장 금지

## 동시성

SQLite는 WAL, `busy_timeout=30초`, 짧은 Transaction을 사용합니다. Job Lock은 `message-collector:<SID>` Key로 잡습니다. 여러 Backend Process와 1~2백만 Raw 행을 장기 운영한다면 Oracle/PostgreSQL Repository로 교체합니다.

## 공통 Response

```python
return ok(rows, meta={"count": len(rows)})
```

```json
{"success":true,"data":[],"meta":{"count":0}}
```


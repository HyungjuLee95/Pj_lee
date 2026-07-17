# Backend 05 — 안전한 5분 Message Collector

## 코드

| 파일 | 역할 |
|---|---|
| `code/service.py` | Watermark, Overlap, Split, 저장, Retention |
| `code/router.py` | 수동 실행/상태 REST |
| `code/jobs.py` | POP/PMP/PEP/PDP Scheduler 순차 실행 |

목적지: `app/NEW_Features_20260716/message_collector/`.

## 선행 조건

- `_shared`
- `_external_integrations`
- Repository Schema 초기화

## 수동 실행

```http
POST /api/new-features/collector/run
Content-Type: application/json
```

첫 실 PO 검증 Request:

```json
{"sids":["POP"]}
```

전체 Request:

```json
{"sids":["POP","PMP","PEP","PDP"]}
```

Response:

```json
{
  "success":true,
  "data":[{
    "sid":"POP",
    "window_start":"2026-07-17T01:00:00Z",
    "window_end":"2026-07-17T01:05:00Z",
    "fetched":60,
    "upserted":60,
    "incidents":2,
    "purged":0,
    "elapsed_ms":481
  }],
  "meta":{"execution":"sequential"}
}
```

## 상태

```http
GET /api/new-features/collector/status
```

## 알고리즘

1. 최초 `now-5분`, 이후 `last_window_end-1분`
2. Page 100 호출
3. 결과 상한이면 시간 구간을 반으로 분할
4. 30초 구간도 상한이면 실패하여 누락을 숨기지 않음
5. `(sid,message_id)` Upsert
6. 영향받은 SID/5분 Bucket만 재집계
7. Error/30분 이상 Incident Upsert
8. 48시간 Raw를 10,000행 Batch 삭제
9. 전체 성공 후 Watermark 전진

## 일 처리량 기준

```text
500,000/day ≈ 1,736/5분 평균
1,000,000/day ≈ 3,472/5분 평균
5,000,000/day ≈ 17,361/5분 평균
```

실제 Peak는 평균보다 훨씬 높을 수 있습니다. Payload/Audit를 기본 목록 수집에 포함하지 않습니다.

## Scheduler

```dotenv
ENABLE_SCHEDULER=true
NEW_COLLECTOR_SCHEDULER_ENABLED=true
```

POP 1분/5분 수동 호출과 Basis 부하 확인 전에는 두 번째 값을 `false`로 유지합니다.


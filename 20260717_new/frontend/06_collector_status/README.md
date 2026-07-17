# Frontend 06 — Collector 상태와 수동 실행

## 코드

- `code/CollectorStatusPage.tsx`
- 목적지: `frontend/src/NEW_Features_20260716/pages/CollectorStatusPage.tsx`

## 상태 호출

```http
GET /api/new-features/collector/status
```

Response:

```json
{
  "sid":"POP",
  "last_window_end":"2026-07-17T01:05:00Z",
  "last_success_at":"2026-07-17T01:05:03Z",
  "status":"SUCCESS",
  "item_count":72,
  "elapsed_ms":481,
  "detail":"purged=0"
}
```

## 수동 실행

```http
POST /api/new-features/collector/run
Content-Type: application/json

{"sids":["POP","PMP","PEP","PDP"]}
```

Backend는 배열 순서대로 실행하며 병렬 호출하지 않습니다. 실 PO 첫 검증은 반드시 `{"sids":["POP"]}`만 보냅니다.

## 화면 보호 정보

- 5분 Window
- 1분 Overlap
- Page 100
- 최소 Split 30초
- Payload 미수집
- 동시 실행 1개

Hosted Demo에서는 수동 실행을 시뮬레이션하고 실제 SAP를 호출하지 않습니다.


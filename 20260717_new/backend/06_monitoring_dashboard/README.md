# Backend 06 — 시스템·모듈 Dashboard 집계

## 코드

- `code/router.py`
- 목적지: `app/NEW_Features_20260716/monitoring_dashboard/router.py`
- 집계: `_shared/code/repository.py::dashboard_summary`

## API

```http
GET /api/new-features/dashboard/summary
```

Query:

```text
sid                 선택
system_group        ERP/GMDM/POP/PMP/PEP/PDP
module              정확 모듈, group보다 우선
hours               1~168, 기본 24
```

Response:

```json
{
  "period_hours":24,
  "totals":{
    "total":10000,
    "success":9900,
    "error":30,
    "processing":70,
    "average_size_bytes":184320,
    "max_size_bytes":2480000,
    "average_duration_ms":1320,
    "max_duration_ms":28450
  },
  "hourly":[],
  "modules":[],
  "open_incidents":{"long_running":2,"errors":5}
}
```

## 효율

Dashboard는 `nf_message_recent` 전체를 Scan하지 않고 `nf_metric_5m`을 합산합니다. 평균은 `total_size/sized_count`, `total_duration/completed_count`로 계산해 평균의 평균 오류를 막습니다.


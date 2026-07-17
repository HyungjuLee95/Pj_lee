# Frontend 04 — I/F별 성능 분석

## 코드

- `code/PerformanceAnalysisPage.tsx`
- 목적지: `frontend/src/NEW_Features_20260716/pages/PerformanceAnalysisPage.tsx`

## 호출

```http
GET /api/new-features/performance/interfaces
```

Query:

```text
sid=PMP
interface_name=IF_ERP
system_code=HQ0001
hours=24
limit=200
```

Response:

```json
{
  "sid":"PMP",
  "interface_name":"IF_ERP_GMDM_CUSTOMER",
  "source_system":"HQ0001",
  "target_system":"HQ0164",
  "module_name":"ERP-SD",
  "total":92410,
  "success":91380,
  "error":24,
  "processing":1006,
  "average_size_bytes":94000,
  "max_size_bytes":1240000,
  "average_duration_ms":820,
  "max_duration_ms":9400
}
```

시간 Chart가 필요할 때:

```http
GET /api/new-features/performance/hourly?interface_name=IF_ERP_GMDM&hours=24
```

## 의미

- 처리시간: 완료 시각 − 시작 시각의 wall-clock
- Queue와 Retry 시간이 포함될 수 있음
- 크기: SAP Message Metadata byte 값
- 크기 계산을 위해 Payload를 다운로드하지 않음

검색어가 없으면 전체 I/F를 Count 내림차순으로 표시합니다.


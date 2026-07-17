# Backend 07 — 메시지 크기·처리시간 분석

## 코드

- `code/router.py`
- 목적지: `app/NEW_Features_20260716/performance_analysis/router.py`
- Query: Repository `interface_performance`, `hourly_performance`

## I/F 집계

```http
GET /api/new-features/performance/interfaces?interface_name=IF_ERP&system_code=HQ0001&hours=24
```

Query: `sid`, `interface_name`, `system_code`, `hours=1~168`, `limit=1~2000`.

Response 행:

```json
{
  "sid":"POP",
  "interface_name":"IF_ERP_GMDM_MATERIAL",
  "source_system":"HQ0001",
  "target_system":"HQ0164",
  "module_name":"ERP-MM",
  "total":1000,
  "success":990,
  "error":4,
  "processing":6,
  "average_size_bytes":184320,
  "max_size_bytes":2480000,
  "average_duration_ms":1320,
  "max_duration_ms":28450
}
```

## 시간별 집계

```http
GET /api/new-features/performance/hourly?interface_name=IF_ERP_GMDM&hours=24
```

## 데이터 의미

- 완료 메시지 처리시간 = `end_time - start_time`
- 진행 메시지에는 완료 Duration이 없고 `age`는 Incident에서 계산
- Queue/Retry가 포함될 수 있는 wall-clock
- Message Size는 SAP Metadata 값
- Payload를 가져와 크기를 계산하지 않음

Module 내부 Step별 시간은 SAP Performance Monitor 또는 별도 측정 API가 실제 노출될 때 추가합니다.


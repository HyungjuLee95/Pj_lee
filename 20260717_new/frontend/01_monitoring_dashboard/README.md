# Frontend 01 — 시스템·모듈 통합 Dashboard

## 코드

- `code/OperationsDashboardPage.tsx`
- 목적지: `frontend/src/NEW_Features_20260716/pages/OperationsDashboardPage.tsx`

## 선행 조건

- `_shared/api.ts`, `types.ts`, `demo.ts`
- Backend `06_monitoring_dashboard`

## 호출

```http
GET /api/new-features/dashboard/summary
```

Query:

```text
sid=POP                    선택
system_group=ERP           선택
module=ERP-MM              선택, group보다 우선
hours=24                   1~168
```

Frontend 예:

```ts
const params = new URLSearchParams({ hours: "24" });
params.set("sid", "POP");
params.set("system_group", "ERP");
const response = await featureApi.dashboard(params);
```

Response 핵심:

```json
{
  "success": true,
  "data": {
    "period_hours": 24,
    "totals": {
      "total": 846230,
      "success": 834912,
      "error": 1738,
      "processing": 9580,
      "average_size_bytes": 184320,
      "max_size_bytes": 2480000,
      "average_duration_ms": 1320,
      "max_duration_ms": 28450
    },
    "hourly": [],
    "modules": [],
    "open_incidents": {"long_running": 4, "errors": 12}
  }
}
```

## 화면 기능

- ERP/GMDM/POP/PMP/PEP/PDP Filter
- 총 실행·성공·오류·30분 이상 KPI
- 5분 집계를 시간 단위로 합산한 Bar Chart
- 평균/최대 메시지 크기와 처리시간
- 모듈별 성공률 Table
- API 연결 여부 Badge

Backend 미연결 시 동일 Type의 `demoDashboard`를 표시합니다.


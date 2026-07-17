# Frontend 05 — 오류·30분 이상 Incident

## 코드

- `code/IncidentHistoryPage.tsx`
- 목적지: `frontend/src/NEW_Features_20260716/pages/IncidentHistoryPage.tsx`

## 호출

```http
GET /api/new-features/incidents?incident_type=LONG_RUNNING&resolved=false&limit=200
```

지원 Query:

```text
sid
incident_type=ERROR|LONG_RUNNING
interface_name
resolved=true|false
limit=1~2000
```

Response:

```json
{
  "incident_key":"LONG_RUNNING:POP:message-id",
  "incident_type":"LONG_RUNNING",
  "sid":"POP",
  "message_id":"message-id",
  "interface_name":"IF_POP_ERP_ORDER",
  "module_name":"POP",
  "status":"PROCESSING",
  "first_seen_at":"2026-07-17T01:00:00Z",
  "age_seconds":2580,
  "detail":"30분 이상 처리 중"
}
```

운영자 확인 처리:

```http
PATCH /api/new-features/incidents/{URL_ENCODED_INCIDENT_KEY}/resolve
```

Error Group Backend:

```http
GET /api/new-features/errors/groups?sid=PMP&hours=48&limit=100
```

현재 화면은 Incident 목록을 표시합니다. Error Group 별도 화면은 다음 단계이며, Backend는 URL·UUID·숫자 등을 치환한 정확 Signature Group까지 제공합니다. AI 유사도는 아직 적용하지 않습니다.


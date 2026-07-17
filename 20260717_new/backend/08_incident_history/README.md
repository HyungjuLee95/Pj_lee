# Backend 08 — 위험 Message 영구 이력

## 코드

- `code/router.py`
- 목적지: `app/NEW_Features_20260716/incident_history/router.py`
- 생성/해결 Logic: Repository `store_messages`, `resolve_incident`

## 생성 조건

```text
status=ERROR → ERROR Incident
비최종 상태 AND observed_at-start_time >= 30분 → LONG_RUNNING Incident
```

Key:

```text
ERROR:<SID>:<MESSAGE_ID>
LONG_RUNNING:<SID>:<MESSAGE_ID>
```

Overlap으로 같은 메시지를 다시 봐도 한 행만 유지합니다. Long-running 메시지가 SUCCESS/ERROR/CANCELLED가 되면 `resolved_at`을 기록합니다.

## 목록

```http
GET /api/new-features/incidents?sid=POP&incident_type=LONG_RUNNING&resolved=false&limit=200
```

## 수동 확인

```http
PATCH /api/new-features/incidents/{incident_key}/resolve
```

Response:

```json
{"success":true,"data":{"incident_key":"ERROR:POP:id","resolved":true}}
```

확인 처리는 삭제가 아닙니다. Raw 48시간 Retention과 관계없이 Incident는 영구 보관합니다.


# Frontend 03 — 시스템 연결 관계

## 코드

- `code/SystemTopologyPage.tsx`
- 목적지: `frontend/src/NEW_Features_20260716/pages/SystemTopologyPage.tsx`

## 선행 조건

- Interface Inventory에 Source/Target이 저장되어 있어야 함
- Backend `04_system_topology`

## 호출

```http
GET /api/new-features/topology?sid=POP&system_code=HQ0001
```

모든 Query는 선택입니다.

Response:

```json
{
  "success": true,
  "data": {
    "nodes": [
      {"id":"HQ0001","label":"HQ0001"},
      {"id":"HQ0164","label":"HQ0164"}
    ],
    "edges": [
      {
        "source":"HQ0001",
        "target":"HQ0164",
        "interface_count":2,
        "interfaces":["IF_ERP_GMDM_MATERIAL","IF_ERP_GMDM_CUSTOMER"]
      }
    ]
  }
}
```

## 화면 기능

현재는 외부 Graph Library 없이 Source → Target Card로 표시합니다. 내부망에서 Graph를 추가해도 API Contract는 유지합니다. Edge 클릭 시 I/F 목록 화면으로 이동하는 기능은 후속 확장점입니다.


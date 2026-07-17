# Backend 04 — 시스템 Topology

## 코드

- `code/router.py`
- 목적지: `app/NEW_Features_20260716/system_topology/router.py`
- 계산: `_shared/code/repository.py::topology`

## API

```http
GET /api/new-features/topology?sid=POP&system_code=HQ0001
```

Response:

```json
{
  "nodes":[{"id":"HQ0001","label":"HQ0001"}],
  "edges":[{
    "source":"HQ0001",
    "target":"HQ0164",
    "interface_count":2,
    "interfaces":["IF_A","IF_B"]
  }]
}
```

별도 SAP 호출을 하지 않고 Interface Inventory에서 계산합니다. 따라서 Inventory Snapshot 성공 후 실행해야 합니다.


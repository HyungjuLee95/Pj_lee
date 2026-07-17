# Frontend 02 — Namespace·시스템 I/F 현황

## 코드

- `code/NamespaceInventoryPage.tsx`
- 목적지: `frontend/src/NEW_Features_20260716/pages/NamespaceInventoryPage.tsx`

## 선행 조건

- Backend `02_namespace_parser`, `03_interface_inventory`
- Frontend `_shared`

## 호출 1 — 관련 I/F

```http
GET /api/new-features/interfaces?system_code=HQ0001&direction=both&limit=200
```

Response 행:

```json
{
  "sid": "POP",
  "interface_name": "IF_ERP_GMDM_MATERIAL",
  "namespace": "http://company/interfaces/HQ0001/HQ0164",
  "source_system": "HQ0001",
  "target_system": "HQ0164",
  "module_name": "ERP-MM"
}
```

## 호출 2 — 전체/송신/수신 수

```http
GET /api/new-features/interfaces/system-summary?system_code=HQ0001
```

```json
{
  "system_code": "HQ0001",
  "total_count": 9,
  "source_count": 5,
  "target_count": 4
}
```

## 화면 판정

Namespace `.../HQ0001/HQ0164`에서 HQ0001은 Source, HQ0164는 Target입니다. 검색 코드와 같은 Cell을 파란 Badge로 표시합니다. 관련 I/F 전체 수는 Source/Target 합을 무조건 더하지 않고 행의 Union Count를 사용합니다.

입력은 `AA9999` 형식을 사용합니다. 실제 회사 코드 규칙이 다르면 Backend 정규식과 Frontend Input Pattern을 함께 변경합니다.


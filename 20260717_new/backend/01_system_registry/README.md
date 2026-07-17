# Backend 01 — 시스템·모듈 Registry

## 코드

- `code/router.py`
- 목적지: `app/NEW_Features_20260716/system_registry/router.py`
- 실제 저장 로직: `_shared/code/repository.py`

## 목적

ERP, GMDM, POP, PMP, PEP, PDP와 세부 모듈을 코드로 관리합니다. 기본 Sample:

```text
HQ0001 ERP: FI, CO, MM, SD
HQ0164 GMDM: MATERIAL, CUSTOMER
HQ1001 POP
HQ1002 PMP
HQ1003 PEP
HQ1004 PDP
```

회사 실제 코드로 Registry를 수정해야 합니다.

## 조회

```http
GET /api/new-features/registry/systems?sid=POP&system_group=ERP
```

## 등록/수정

```http
PUT /api/new-features/registry/systems
Content-Type: application/json
```

```json
{
  "sid":"POP",
  "system_code":"HQ0001",
  "system_name":"ERP",
  "system_group":"ERP",
  "module_name":"PP",
  "enabled":true
}
```

Response는 저장된 동일 필드와 `updated_at`을 반환합니다. Key는 `(sid, system_code, module_name)`입니다.


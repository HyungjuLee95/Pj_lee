# Backend 03 — 시스템별 송·수신 I/F Inventory

## 코드

- `code/router.py`
- 목적지: `app/NEW_Features_20260716/interface_inventory/router.py`
- Query/Schema: `_shared/code/repository.py`

## 원천

Demo에서는 Seed Row를 사용합니다. Live에서는 Directory SOAP의 Integrated Configuration Query → Read 결과를 정규화해 `nf_interface_inventory`에 Upsert해야 합니다.

필수 정규화 필드:

```json
{
  "sid":"POP",
  "interface_name":"IF_ERP_GMDM_MATERIAL",
  "namespace":"http://company/interfaces/HQ0001/HQ0164",
  "source_system":"HQ0001",
  "target_system":"HQ0164",
  "module_name":"ERP-MM",
  "sender_component":"BS_ERP",
  "receiver_component":"BS_GMDM"
}
```

## 목록 API

```http
GET /api/new-features/interfaces
```

Query: `sid`, `system_code`, `module`, `q`, `direction=source|target|both`, `limit=1~2000`.

## 시스템 집계

```http
GET /api/new-features/interfaces/system-summary?system_code=HQ0001
```

```json
{"system_code":"HQ0001","total_count":9,"source_count":5,"target_count":4}
```

`total_count`는 행의 Union Count이므로 Self-loop를 두 번 세지 않습니다.


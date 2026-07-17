# Backend 02 — Namespace Parser

## 코드

- `code/namespace_parser.py`: 순수 Parser
- `code/router.py`: REST Endpoint
- 목적지: `app/NEW_Features_20260716/namespace_parser.py`, `namespace_inventory/router.py`

## 규칙

정규식 기본값:

```text
AA9999 = 영문 2자리 + 숫자 4자리
```

Namespace에서 찾은 시스템 코드 중 마지막 두 개를 Source/Target으로 사용합니다.

```text
.../HQ0001/HQ0164
source=HQ0001
target=HQ0164
```

코드가 3개 이상이면 마지막 두 개를 사용하고 `WARNING`, 한 개면 Target을 비우고 `WARNING`, 없으면 `UNRESOLVED`입니다.

## API

```http
POST /api/new-features/namespaces/parse
```

```json
{"namespace":"http://company/interfaces/HQ0001/HQ0164"}
```

```json
{
  "success":true,
  "data":{
    "source_system":"HQ0001",
    "target_system":"HQ0164",
    "system_codes":["HQ0001","HQ0164"],
    "status":"RESOLVED",
    "warning":null
  }
}
```

회사 코드 형식이 다르면 정규식, Pydantic Pattern, Frontend Input Pattern을 함께 수정합니다.


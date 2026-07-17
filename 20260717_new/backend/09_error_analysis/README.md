# Backend 09 — 오류 Signature Group

## 코드

- `code/error_signature.py`: 문자열 정규화와 SHA-256 Signature
- `code/router.py`: Group 조회
- 목적지: `app/NEW_Features_20260716/error_signature.py`, `error_analysis/router.py`

## 정규화

다음 가변값을 Placeholder로 바꿉니다.

```text
URL → <url>
UUID → <uuid>
긴 Hex ID → <id>
숫자 → <n>
공백 → 한 칸
```

정규화 문자열의 SHA-256 앞 20자를 Signature로 사용합니다.

## API

```http
GET /api/new-features/errors/groups?sid=PMP&hours=48&limit=100
```

Response:

```json
{
  "error_signature":"a1b2c3...",
  "error_normalized":"http <n> target timeout message <n>",
  "count":7,
  "first_seen_at":"...",
  "last_seen_at":"...",
  "interfaces":"IF_A,IF_B"
}
```

현재는 정확 Signature Group입니다. 임베딩/유사도는 오류 표본과 검증 기준을 확보한 뒤 추가합니다.


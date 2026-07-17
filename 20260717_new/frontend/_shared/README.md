# Frontend 공통 코드

## 포함 파일

| 파일 | 역할 | 목적지 |
|---|---|---|
| `code/api.ts` | 신규 REST 호출을 한 곳에 모음 | `frontend/src/NEW_Features_20260716/api.ts` |
| `code/types.ts` | Request/Response 화면 타입 | 동일 폴더 `types.ts` |
| `code/demo.ts` | Backend가 없는 Hosted Demo 데이터 | 동일 폴더 `demo.ts` |
| `code/components/FeatureHeader.tsx` | 기능 페이지 공통 Header | `components/FeatureHeader.tsx` |

## API Base URL

공통 `fetchJson`이 사용하는 환경변수:

```dotenv
NEXT_PUBLIC_API_BASE_URL=http://10.158.29.89:8000
```

위 주소는 PO Pulse Backend 예시이며 SAP PO Host가 아닙니다.

## 공통 응답

```json
{
  "success": true,
  "data": {},
  "meta": {"count": 10}
}
```

## 검증

```powershell
npm run lint
npm run build
```


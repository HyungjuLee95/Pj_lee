# Frontend 이식 안내

## 순서

```text
_shared
→ 01~06 기능 Page
→ _integration/NewFeatureRouter
→ View Type 및 Navigation
→ PoMonitor
→ globals.css
```

Frontend는 Backend REST 응답을 사용하며, 연결 실패 시 `demo.ts`로 전환합니다. 사내망에서는 `NEXT_PUBLIC_API_BASE_URL=http://<backend-host>:8000`을 지정합니다.

기능별 폴더의 README에는 호출 URL, Query/Body, Response 핵심 필드와 화면 동작이 적혀 있습니다.


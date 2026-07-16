# NEW_Features_20260716

신규 화면은 `NewFeatureRouter.tsx`에서 기능별 Page로 분기합니다. `api.ts`만 Backend REST를 알고 각 Page는 `types.ts`의 정규화 모델을 사용합니다. 공개 Hosted Site처럼 Backend가 없으면 `demo.ts`로 전환되며, 내부망에서는 `NEXT_PUBLIC_API_BASE_URL`만 Python Backend 주소로 지정합니다.

기능/호출/이식 상세는 `backend/new_docs_20260716`을 참고합니다.


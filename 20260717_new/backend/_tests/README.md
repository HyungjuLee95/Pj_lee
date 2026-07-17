# Backend 검증 Test

`test_new_features_20260716.py`를 `backend/tests`로 복사합니다.

검증 범위:

- Namespace 마지막 두 시스템 코드
- Source/Target/Union I/F Count
- Message Upsert 중복 방지
- Long-running Incident 영구 이력
- 오류 Signature 정규화
- 신규 REST Contract
- Demo Collector 실행

```powershell
cd backend
python -m pytest -q
```

기존 작업 환경에서는 Backend 전체 13개 Test가 통과했습니다. 내부망 Python 3.11.7에서 다시 실행해야 합니다.


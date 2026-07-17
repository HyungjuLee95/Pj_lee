# Source Snapshot Manifest

## 기준

```text
원본 프로젝트: D:\toyproject\hynix-po-monitor
기준 Commit: 11c426b619181c87fe589710a80c83a3f6cce340
패키지 생성일: 2026-07-17 Asia/Seoul
Python 목표: 3.11.7
React: 19.2.7
npm: 11.13.0
```

사용자가 별도로 수정 중인 `docs/FRONTEND_GUIDE.md`는 이 패키지에 복사하거나 변경하지 않았습니다.

## 원본 코드군

```text
backend/app/NEW_Features_20260716
backend/app/new_integrations_20260716
backend/app/shared_20260716
backend/scripts/probe_sap_wsdl.py
backend/scripts/benchmark_new_features.py
backend/tests/test_new_features_20260716.py
frontend/src/NEW_Features_20260716
```

## 통합 파일 스냅샷

```text
backend/app/main.py
backend/app/core/config.py
backend/app/scheduler.py
.env.example
frontend/src/config/navigation.ts
frontend/src/types/monitor.ts
frontend/src/components/PoMonitor.tsx
frontend/app/globals.css
```

## 참고 문서

이전 상세 문서 11개를 `backend/_reference_docs`에 그대로 포함했습니다. 기능별 README를 먼저 읽고, SAP 호출·부하·DB·운영 설명이 더 필요할 때 참고합니다.

## 검증 기준

- `code` 스냅샷과 원본의 SHA-256 동일성
- 모든 기능 폴더에 README 존재
- Python 파일 AST Parse 성공
- Frontend 원본 lint/test/build 성공 상태
- 기존 사용자 수정 파일 미포함


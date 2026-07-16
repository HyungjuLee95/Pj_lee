# PO Pulse 사내 LLM 인수인계 문서

이 디렉터리는 인터넷이 차단된 내부망에서 개발자 또는 사내 LLM이 프로젝트를 이어받기 위한 문서 묶음이다.

## 읽는 순서

1. [LLM_HANDOFF.md](./LLM_HANDOFF.md) — 현재 상태, 설계 원칙, 구현 경계, 작업 우선순위
2. [PROJECT_STRUCTURE.md](./PROJECT_STRUCTURE.md) — 실제 폴더 트리, 원본 파일 대응, 사내 코드 삽입 위치
3. [SAP_PO_EXTENSION_ROADMAP.md](./SAP_PO_EXTENSION_ROADMAP.md) — SAP PO API 기반의 추가 기능, 실연동 순서, 보안 경계
4. [API_REFERENCE.md](./API_REFERENCE.md) — 모든 HTTP API의 파라미터, 응답, 호출 서비스
5. [FRONTEND_GUIDE.md](./FRONTEND_GUIDE.md) — 화면 구조, 메뉴, API 연결, 디자인 유지 규칙
6. [INTERNAL_NETWORK_RUNBOOK.md](./INTERNAL_NETWORK_RUNBOOK.md) — 내부망 반입, 환경 설정, 실행, 검증
7. [reference/API_SPEC_V6_VIDEO_TRANSCRIPTION.md](./reference/API_SPEC_V6_VIDEO_TRANSCRIPTION.md) — 원본 영상에서 옮긴 v6.0 명세

## 문서 우선순위

내용이 충돌할 경우 다음 순서로 판단한다.

1. 실행되는 현재 코드와 자동화 테스트
2. `API_REFERENCE.md`의 **현재 구현 상태**
3. 원본 `API_SPEC_V6_VIDEO_TRANSCRIPTION.md`
4. README 및 화면 문구

원본 명세는 목표 동작을 설명하고, 현재 코드 문서는 실제 구현 상태를 설명한다. 사내 연동을 추가할 때 API URL과 JSON 계약은 유지하고 서비스 계층 내부만 교체하는 것을 기본 원칙으로 한다.

# PO Pulse

SAP PO 채널, HRD 인터페이스, 메시지, Audit, Oracle 동기화와 워크스페이스를 한 화면에서 관리하는 모니터링 콘솔입니다.

## 고정 환경

- Python `3.11.7`
- React `19.2.7`
- NPM `11.13.0`

## 화면 구성

- 통합 현황과 AI 운영 인사이트
- 채널 모니터 및 일괄 시작/중지
- 메시지 추적과 테스트 메시지
- HRD 인터페이스 및 엑셀 다운로드
- Audit 로그
- Oracle 동기화
- 프로젝트 워크스페이스
- 외부 시스템 연결 설정

## 실행

프론트엔드는 프로젝트 루트에서 `npm run dev`, API는 Python 3.11.7 환경에서 `uvicorn backend.app.main:app --reload`로 실행합니다.

현재 화면은 데모 데이터를 포함합니다. 실제 SAP PO에 연결할 때 `.env.example`을 기준으로 환경 변수를 설정하고 서비스 어댑터를 연결합니다.

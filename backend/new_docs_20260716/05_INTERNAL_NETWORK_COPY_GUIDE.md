# 내부망 복사·설치·실연동 가이드

## 1. 복사할 루트

전체 저장소를 옮기는 것이 가장 안전합니다. 날짜별 코드만 선별해야 하면 다음을 모두 복사합니다.

```text
frontend/src/NEW_Features_20260716
backend/app/NEW_Features_20260716
backend/app/new_integrations_20260716
backend/app/shared_20260716
backend/new_docs_20260716
backend/scripts/probe_sap_wsdl.py
backend/scripts/benchmark_new_features.py
```

그리고 다음 기존 파일의 변경분도 필요합니다.

```text
backend/app/main.py
backend/app/core/config.py
backend/app/scheduler.py
.env.example
frontend/src/types/monitor.ts
frontend/src/config/navigation.ts
frontend/src/components/PoMonitor.tsx
frontend/app/globals.css
```

## 2. 버전 확인

```powershell
py -3.11 --version
node --version
npm --version
```

요구 버전:

```text
Python 3.11.7
React 19.2.7
npm 11.13.0
```

`package.json`은 npm `11.13.x`, Frontend는 React `19.2.7`, Backend `pyproject.toml`은 Python `==3.11.7`로 고정되어 있습니다.

## 3. Backend 설치

```powershell
cd D:\내부경로\hynix-po-monitor\backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Oracle Repository/Sync를 함께 사용할 때만 사내 승인된 wheel로 `oracledb`를 설치합니다.

## 4. Frontend 설치

인터넷이 없는 환경에서는 외부망에서 생성한 npm cache 또는 `node_modules`를 보안 정책에 맞춰 옮겨야 합니다.

```powershell
cd D:\내부경로\hynix-po-monitor
npm ci --offline
npm run build
```

설치 로그의 `packages are looking for funding`은 오류가 아닙니다.

## 5. `.env` 생성

```powershell
Copy-Item .env.example .env
notepad .env
```

첫 실행은 다음처럼 유지합니다.

```dotenv
DEMO_MODE=true
DATABASE_URL=sqlite:///./po_pulse.db
ENABLE_SCHEDULER=false
NEW_COLLECTOR_SCHEDULER_ENABLED=false
NEXT_PUBLIC_API_BASE_URL=http://10.158.29.89:8000
```

`10.158.29.89:8000`은 PO Pulse Backend 예시이며 SAP Host가 아닙니다.

실 SAP Host 예시:

```dotenv
SAP_PO_SERVER_MAP_JSON={"POP":"https://pop-po.company.local:50001","PMP":"https://pmp-po.company.local:50001","PEP":"https://pep-po.company.local:50001","PDP":"https://pdp-po.company.local:50001"}
SAP_PO_USER=po-monitor-reader
SAP_PO_PASSWORD=환경변수나 Secret Store에서 주입
```

비밀번호를 `.env.example`, Git, 문서, Frontend에 넣지 않습니다.

## 6. Demo 실행 검증

Backend:

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Frontend:

```powershell
cd D:\내부경로\hynix-po-monitor
npm run dev
```

확인:

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/health'
Invoke-RestMethod 'http://127.0.0.1:8000/api/new-features/dashboard/summary?hours=24'
```

## 7. 실제 WSDL 확보

```powershell
cd backend
$env:SAP_PO_USER = 'po-monitor-reader'
$env:SAP_PO_PASSWORD = '보안 입력값'
python scripts\probe_sap_wsdl.py --wsdl 'https://실제-po-host:50001/AdapterMessageMonitoring/basic?wsdl'
```

결과를 다음 파일로 보관합니다.

```text
internal_fixtures/<SID>/adapter-message-monitoring-operations.txt
internal_fixtures/<SID>/success-response.xml
internal_fixtures/<SID>/error-response.xml
internal_fixtures/<SID>/processing-response.xml
```

Fixture에는 Payload/Password/개인정보를 제거합니다.

## 8. Live Adapter 이식

수정 파일:

```text
backend/app/new_integrations_20260716/sap_message_source.py
```

`fetch_messages`에서 실제 SOAP를 호출한 뒤 반드시 `MessagePage(items, capped)`를 반환합니다. 다른 Dashboard/Incident/Frontend 코드는 수정하지 않습니다.

완료 조건:

- 성공/오류/진행 Fixture Parser Test
- 시간대 UTC 변환 Test
- Message ID 중복 Upsert Test
- 결과 상한 `capped=True` Test
- Password/Payload Log 미출력 Test

## 9. 한 SID 수동 검증

`DEMO_MODE=false`, Scheduler는 계속 끈 상태로:

```powershell
$body = @{ sids = @('POP') } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:8000/api/new-features/collector/run' -ContentType 'application/json' -Body $body
```

PO 측 Heap/GC/DB 응답과 Backend의 `fetched`, `elapsed_ms`를 함께 기록합니다. 문제가 없을 때만 PMP → PEP → PDP 순서로 추가합니다.

## 10. Scheduler 활성화

```dotenv
ENABLE_SCHEDULER=true
NEW_COLLECTOR_SCHEDULER_ENABLED=true
```

재시작 후:

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/api/new-features/collector/status'
```

모든 SID의 `status=SUCCESS`, `last_window_end`가 5분마다 전진하는지 확인합니다.


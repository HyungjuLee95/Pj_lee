# 사내 LLM 전달용 프롬프트

아래 내용을 이 폴더 전체와 함께 사내 LLM에 전달합니다.

```text
너는 SAP PO 7.5와 Python 3.11.7 기반 사내 모니터링 도구를 이식하는 개발자다.

절대 조건:
1. 기존 frontend/backend 구조와 기존 API를 삭제하거나 이름 변경하지 않는다.
2. 신규 코드 위치는 다음을 유지한다.
   - frontend/src/NEW_Features_20260716
   - backend/app/NEW_Features_20260716
   - backend/app/new_integrations_20260716
   - backend/app/shared_20260716
   - backend/new_docs_20260716
3. 기능 계층은 외부 SAP Client를 직접 생성하지 않는다.
4. 외부 연결은 new_integrations_20260716에만 둔다.
5. 실제 WSDL/Fixture에 없는 Operation과 XML 필드를 추측하지 않는다.
6. Payload와 Password 원문을 Log, DB, REST, Frontend에 전달하지 않는다.
7. Scheduler는 수동 한 SID 부하 검증 전 활성화하지 않는다.
8. 5분 window, 1분 overlap, SID 순차 실행, page 100, 30초 최소 split 기본값을 유지한다.
9. Raw metadata는 48시간, ERROR/LONG_RUNNING Incident는 영구 보관한다.
10. 완료 후 Python 3.11.7 pytest, Frontend lint/build, benchmark를 실행하고 결과를 문서화한다.

먼저 할 일:
1. backend/scripts/probe_sap_wsdl.py 결과를 읽는다.
2. success/error/processing XML Fixture의 실제 필드와 시간대를 표로 만든다.
3. backend/app/new_integrations_20260716/sap_message_source.py의 fetch_messages만 구현한다.
4. 각 Fixture를 NormalizedMessage로 변환하는 Test를 작성한다.
5. DEMO_MODE=false, Scheduler=false에서 POP 1분 수동 호출을 검증한다.
6. SAP PO API 응답시간과 Basis 부하 지표를 기록한다.

Definition of Done:
- 실제 WSDL 기반 Parser Test가 존재한다.
- Result Cap/Paging을 감지하고 누락 없이 수집한다.
- Watermark는 전체 저장 성공 후에만 전진한다.
- 같은 Message를 overlap 재수집해도 Aggregate가 증가하지 않는다.
- 30분 진행 메시지는 한 Incident로 유지되고 완료 시 resolved_at이 기록된다.
- 특정 I/F 검색의 건수/크기/처리시간이 SAP 표본과 일치한다.
- 문서 02/03/04/05/07/09를 실제 환경 값으로 갱신한다.
```

## CPA Cache 후속 프롬프트

```text
CPA Cache 기능은 외부 Python에서 SAP JAR를 복사해 직접 실행하지 않는다.
PO Java Runtime에 읽기 전용 Custom Agent를 배포하고 Channel/Binding/ModuleConfig/Node Hash만 HTTPS로 반환한다.
Password는 configured=true와 서버 내부 HMAC만 반환하고 평문/복호문은 반환하지 않는다.
Directory Snapshot과 CPA Snapshot을 정규화한 뒤 Hash/Diff하여 미반영과 노드 불일치를 표시한다.
```


# SAP PO 확장 기능 로드맵

이 문서는 `SAP PO API 분석` 대화에서 정리된 후보를 현재 PO Pulse 구조에 연결한 설계 문서다. 목적은 사내망에서 후속 개발을 맡는 LLM 또는 개발자가 현재 구현된 범위, 실제 SAP PO WSDL 확인 후 연결할 범위, 보안상 제공하면 안 되는 범위를 혼동하지 않게 하는 것이다.

> 중요: 아래 SAP PO 서비스명, Operation, 응답 모델은 PO 버전과 Support Package에 따라 달라질 수 있다. 실제 연결 전에는 대상 PO의 WSDL, 권한, 테스트 SID에서 반드시 검증한다.

## 1. 현재 구현과 추가 후보의 경계

| 영역 | 현재 상태 | 추가 방향 |
|---|---|---|
| Channel Inventory / Detail | Demo 응답과 Directory 조회 경계 구현 | 실제 `CommunicationChannel` Query/Read 응답 어댑터 연결 |
| Channel Start / Stop | 요청 검증 및 Demo 상태 변경 | 외부 제어 채널에 한해 Runtime 관리 인터페이스 연결 |
| HRD | SQL 파싱·조회·Excel 구조 구현 | 실제 PO Read 및 HANA/사내 데이터 소스 연결 |
| Audit | 2단계 SOAP 호출 구조 구현 | 실제 메시지 검색·Audit Log WSDL fixture와 매핑 |
| Dashboard | Demo 요약 수치 표시 | 5분 단위 집계·알림·추세 데이터 연결 |
| Oracle / 사용자 / 백업 | 경계와 Scheduler 구조 구현 | 사내 DB·계정 소스 검증 후 활성화 |

현재 상단의 메시지/오류 수치는 실연동 Collector가 연결되기 전까지 화면 검증용 데이터다. 운영 지표로 사용하면 안 된다.

## 2. SAP PO 데이터 원천별 역할

```text
Directory API
  -> 설계·활성화 기준의 ICO, Channel, Mapping, Adapter 설정

CPA Cache (PO 내부 읽기 전용 Agent)
  -> AAE가 실제 런타임에 보유한 Channel, Binding, Module 설정

Runtime Channel 관리 인터페이스
  -> Channel 상태, 외부 제어 Start / Stop / Status

Adapter Message Monitoring SOAP
  -> 기간별 메시지 수, 상태, 오류, Audit Log
```

한 서비스에서 모든 화면 데이터를 받는 구조가 아니다. 수집 결과는 백엔드에서 공통 모델로 정규화하고, 프론트에는 JSON 계약만 제공한다.

## 3. 우선순위별 추가 기능

### Phase 0 — 실연동 준비

- SID별 Host, HTTPS Port, WSDL URL, Service/Operation, 계정 Role을 표로 확정한다.
- `IntegratedConfigurationInService`와 PO 7.5 전용 후보 서비스의 가용성을 WSDL로 확인한다.
- 읽기 계정, 채널 제어 계정, 설정 변경 계정을 분리한다.
- 네트워크 Timeout, 재시도, 동시 호출 수, 최대 페이지 크기를 설정값으로 둔다.
- 실제 SOAP 응답 1~2건을 개인정보·비밀값 제거 후 fixture로 보관하고 테스트에 사용한다.

### Phase 1 — 구성 자산과 연결 구조

목표는 채널 목록을 넘어 인터페이스 전체 흐름을 보여주는 것이다.

- ICO Inventory: Sender, Interface, Receiver, QoS, Routing, Operation Mapping
- Channel Inventory: Component, Direction, Adapter, Protocol, Module, 최근 변경자/시간
- Topology: `송신 시스템 -> 인터페이스 -> Mapping -> 수신 시스템/채널` 그래프
- Adapter 통계: REST, SOAP, JDBC, SFTP, File, IDoc 등 사용량
- Snapshot / Diff: 이전 수집본과 현재 수집본의 URL, QoS, Mapping, Module 변경 감지

권장 내부 API 후보:

```text
GET /api/sap-po/inventory/icos
GET /api/sap-po/topology
GET /api/sap-po/snapshots
GET /api/sap-po/changes
```

권장 저장 모델:

```text
po_system
collection_snapshot
directory_object
integrated_configuration
communication_channel
channel_attribute
ico_channel_relation
configuration_change
```

### Phase 2 — 런타임 Channel 상태와 안전한 운영 제어

- 채널별 `RUNNING`, `STOPPED`, `ERROR`, 상태 메시지, 수집 시각 표시
- Component / Adapter / Direction별 필터와 일괄 상태 갱신
- 선택 채널 Start / Stop: 대상 수, 사유, 이중 확인, 실행 결과, 사후 상태 재조회
- 전체 Stop 같은 고위험 작업은 별도 권한·승인·감사 로그 없이는 제공하지 않는다.
- External Control 전환은 공개 API 여부가 불확실하므로 표준 NWA 절차로 처리하고, 애플리케이션에서는 상태만 표시한다.

권장 내부 API 후보:

```text
GET  /api/sap-po/runtime/channels
POST /api/sap-po/channels/control
GET  /api/sap-po/operations/history
```

## 4. 메시지 모니터링

`AdapterMessageMonitoring` 계열 SOAP 서비스가 실제 대상 PO에서 제공되는지 확인한 뒤 연결한다. 메시지 수는 채널 속성이 아니라 기간과 조건을 둔 검색 결과의 집계값이다.

- 5분/15분 bucket별 전체·성공·오류·처리 중 건수
- Interface, Component, Channel, 상태별 필터
- 최근 오류 목록과 오류 코드/텍스트
- 특정 Message ID의 Audit Log 상세
- 오류율, 처리량, 장기 처리 건을 통한 SLO/알림

권장 내부 API 후보:

```text
GET /api/sap-po/runtime/messages/metrics?from=&to=&bucket=5m
GET /api/sap-po/runtime/messages/errors
GET /api/sap-po/runtime/messages/{message_id}/audit
```

수집 원칙:

- 기본 수집 창은 최대 5~15분으로 제한한다.
- 목록은 페이지네이션하고, Audit Log는 오류 상세 화면에서만 요청한다.
- 전체 기간 메시지·전체 Audit Log·Payload 일괄 수집을 금지한다.
- 수집 동시성, 결과 수, Timeout을 제한해 PO Java Heap 부하를 막는다.

권장 저장 모델:

```text
channel_runtime_status
channel_message_metric
message_error
operation_audit
```

## 5. CPA Cache 기반 기능 — 읽기 전용

CPA Cache는 Directory API를 대체하지 않는다. Directory가 설계/활성화 기준이라면 CPA Cache는 AAE 런타임에 반영된 구성 기준이다. 일반 외부 백엔드가 SAP 내부 Java API를 직접 호출하는 방식보다, PO 내부에 읽기 전용 CPA Agent를 배포해 필요한 정보만 HTTPS/SOAP 또는 REST로 노출하는 구성이 적합하다.

제공 가능한 화면 기능:

- Directory에 있지만 CPA Cache에 없는 채널
- CPA Cache에만 남아 있는 오래된 채널
- URL, Timeout, Module 순서, Binding, Mapping 등 설정 불일치
- 노드별 Cache Hash와 최종 갱신시간 비교
- 실제 런타임 라우팅 조회: Sender/Receiver/Interface 입력 시 선택 Binding·Channel·Mapping 표시
- Module Chain 및 Adapter Attribute 품질 점검

권장 내부 API 후보:

```text
GET /api/sap-po/cpa/health
GET /api/sap-po/cpa/diff
GET /api/sap-po/cpa/routing-test
GET /api/sap-po/cpa/nodes
```

## 6. 환경 비교와 거버넌스

- DEV / QA / PRD 사이 ICO, Channel, Mapping, Module Diff
- 환경별로 허용되는 Hostname·Directory·계정 Alias 차이는 Rule로 제외
- 비정상 차이: Adapter Type, QoS, Mapping, Routing Rule, Module 순서
- 변경 Preview, 영향받는 인터페이스 조회, 승인, 실행 이력, Rollback 계획
- 실제 Directory 변경은 Change List WSDL과 운영 승인 절차가 검증된 뒤에만 추가한다.

## 7. 보안 비협상 원칙

채널 비밀번호나 인증서 비밀값은 화면·REST 응답·로그·일반 DB에 평문으로 보관하거나 전송하지 않는다.

- 민감 Attribute는 `configured`, `sensitive`, `displayValue: "********"` 수준으로만 반환한다.
- 비밀값 비교가 필요하면 서버 내부에서만 HMAC/Fingerprint를 만들고 원문은 즉시 폐기한다.
- Payload는 기본 미수집이며, 관리자의 단건 실시간 조회만 별도 권한과 감사 로그로 허용한다.
- 읽기, Channel 제어, 설정 변경 계정을 분리한다.
- 변경 작업에는 사유, 대상 목록, 승인자, 전/후 상태, 결과를 `operation_audit`에 남긴다.
- 내부 Cache Refresh 프로토콜, DB 직접 조회, 비공개 화면 요청 재현은 표준 지원·보안 승인 없이는 제품 기능으로 채택하지 않는다.

## 8. 프론트 메뉴 제안

현재 디자인 언어를 유지하면서 아래 메뉴를 기능 단위 view로 분리한다.

```text
모니터링
  - Dashboard
  - Channel Runtime
  - Message Metrics
  - Error / Audit

구성 자산
  - ICO Inventory
  - Channel Inventory
  - Topology
  - Directory ↔ CPA Diff

운영 관리
  - Channel Control
  - Change Preview / Approval
  - Environment Drift

관리
  - PO System / Credential Reference
  - Alert Policy
  - Operation Audit
```

## 9. 사내망 인수인계 시 구현 순서

1. 대상 PO에서 WSDL·Role·테스트 SID를 확정한다.
2. Channel / ICO Read의 실제 fixture를 확보하고 Demo fixture를 교체한다.
3. Channel 상태 수집을 연결하고, 읽기 전용 Dashboard를 먼저 운영한다.
4. 메시지 Collector를 5분 단위로 연결해 추세/오류 지표를 만든다.
5. CPA Agent로 Directory-런타임 Diff를 추가한다.
6. 마지막에만 승인·감사·Rollback이 포함된 Start/Stop 및 설정 변경을 개방한다.

이 순서는 구성 조회와 가시성을 먼저 안정화하고, 운영 영향이 큰 제어·변경 기능을 나중에 도입하기 위한 것이다.

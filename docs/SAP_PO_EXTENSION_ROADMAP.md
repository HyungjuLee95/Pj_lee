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

## 10. 구현자가 먼저 알아야 하는 호출 방식

| 구분 | 호출 주체 | 실제 대상 | 방식 | 인증 | 응답 |
|---|---|---|---|---|---|
| Directory 구성 조회 | FastAPI Backend | SAP PO Integration Directory | SOAP 1.1/XML | HTTP Basic + 조회 Role | SOAP XML |
| Channel 실행 상태/제어 | FastAPI Backend | Adapter Framework | HTTP GET 또는 POST | HTTP Basic + Channel Admin Action | XML |
| 메시지 검색/Audit | FastAPI Backend | PO Message Monitoring Service | SOAP/XML | HTTP Basic + Monitor Role | SOAP XML |
| CPA Cache 조회 | PO 내부 CPA Agent | 로컬 CPA Cache Java API | Java API | PO 내부 실행 권한 | Java 객체 |
| CPA Agent 조회 | FastAPI Backend | PO 내부에 배포한 CPA Agent | 권장: HTTPS REST/JSON | 별도 Service 계정 또는 mTLS | JSON |
| Snapshot/Diff/Drift | FastAPI Backend | 자체 DB | 내부 Python/SQL | 애플리케이션 권한 | JSON |

프론트엔드는 SAP PO를 직접 호출하지 않는다. 브라우저는 오직 FastAPI의 `/api/...` JSON API만 호출한다.

```text
React
  -> FastAPI Router
  -> Service / Collector
  -> SAP SOAP, ChannelAdminServlet, CPA Agent
  -> Normalizer
  -> SQLite/PostgreSQL Snapshot
  -> React용 JSON
```

### 10.1 SOAP 공통 요청

Directory API의 WSDL 패턴은 다음과 같다.

```text
https://<po-host>:<port>/<ServiceName>InService/<ServiceName>ImplBean?wsdl
```

SOAP 호출 Header 예시:

```http
POST /CommunicationChannelInService/CommunicationChannelInImplBean HTTP/1.1
Host: po-prd.company.local:50001
Authorization: Basic <base64(user:password)>
Content-Type: text/xml; charset=utf-8
SOAPAction: "<WSDL binding에 선언된 값>"
```

SOAPAction, XML namespace, Request Root 이름은 문서 예제를 하드코딩하지 말고 **실제 WSDL binding**에서 가져온다. Python에서는 Zeep가 이를 처리하도록 한다.

```python
from zeep import Client
from zeep.transports import Transport

client = Client(wsdl=wsdl_url, transport=Transport(session=session))
operations = sorted(client.service._binding._operations)
```

WSDL을 처음 연결할 때는 `operations`와 `client.get_type()` 결과를 `docs/internal-wsdl/<SID>/`에 민감정보 없이 기록한다. 사내 LLM은 그 파일을 기준으로 요청 DTO를 확정한다.

### 10.2 외부 호출 결과 공통 상태

외부 시스템 오류를 빈 배열로 바꾸지 않는다. 모든 Collector는 다음 상태 중 하나를 반환하거나 예외에 매핑한다.

```text
SUCCESS
PARTIAL_SUCCESS
AUTHENTICATION_FAILED
AUTHORIZATION_FAILED
CONNECTION_FAILED
TIMEOUT
SOAP_FAULT
PARSE_FAILED
RATE_LIMITED
NOT_SUPPORTED
```

FastAPI 공통 오류 응답 권장 형식:

```json
{
  "success": false,
  "error": {
    "code": "SAP_SOAP_FAULT",
    "message": "CommunicationChannel Read failed",
    "sid": "PMP",
    "retryable": false,
    "correlation_id": "8b55b67c-..."
  }
}
```

SAP의 원본 Fault XML, Authorization Header, 비밀번호, Payload는 API 응답이나 일반 로그에 포함하지 않는다.

## 11. 기능 1 — Communication Channel Inventory와 Detail

### 11.1 실제 SAP 호출

| 항목 | 값 |
|---|---|
| 방식 | SOAP 1.1 |
| WSDL | `/CommunicationChannelInService/CommunicationChannelInImplBean?wsdl` |
| Endpoint | `/CommunicationChannelInService/CommunicationChannelInImplBean` |
| Operation | `Query` 후 `Read` |
| 조회 필수 Key | `ComponentID`, `ChannelID` (`PartyID`는 구성에 따라 포함) |

전체 조회는 `Query`로 채널 ID 목록을 받고, 상세는 `Read`로 가져온다. 한 번에 전달 가능한 ID 수는 실제 WSDL과 테스트 결과에 따라 `50~200` 범위로 설정한다.

Query 요청의 개념 예시:

```xml
<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/"
                  xmlns:bas="http://sap.com/xi/BASIS">
  <soapenv:Header/>
  <soapenv:Body>
    <bas:CommunicationChannelQueryRequest>
      <!-- 빈 조건: 전체. 운영에서는 Component/Channel 조건 사용 권장 -->
    </bas:CommunicationChannelQueryRequest>
  </soapenv:Body>
</soapenv:Envelope>
```

Read 요청의 개념 예시:

```xml
<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/"
                  xmlns:bas="http://sap.com/xi/BASIS">
  <soapenv:Header/>
  <soapenv:Body>
    <bas:CommunicationChannelReadRequest>
      <CommunicationChannelID>
        <PartyID></PartyID>
        <ComponentID>H00164_P</ComponentID>
        <ChannelID>JDBC_Sender_DIST_HRD00409</ChannelID>
      </CommunicationChannelID>
    </bas:CommunicationChannelReadRequest>
  </soapenv:Body>
</soapenv:Envelope>
```

실제 응답에서 정규화할 필드:

```text
CommunicationChannelID.PartyID
CommunicationChannelID.ComponentID
CommunicationChannelID.ChannelID
Direction
AdapterMetadata.Name / Namespace
TransportProtocol / Version
MessageProtocol / Version
AdapterEngineName
AdministrativeData.LastChangeUserAccountID
AdministrativeData.LastChangeDateTime
AdapterSpecificAttribute[]
AdapterSpecificTableAttribute[]
ModuleProcess.ProcessStep[]
```

### 11.2 PO Pulse 내부 REST 계약

```http
GET /api/sap-po/channels/inventory?sid=PMP&component_id=H00164_P
```

권장 응답:

```json
{
  "success": true,
  "data": [
    {
      "sid": "PMP",
      "party_id": "",
      "component_id": "H00164_P",
      "channel_id": "JDBC_Sender_DIST_HRD00409",
      "direction": "Sender",
      "adapter_type": "JDBC",
      "transport_protocol": "JDBC",
      "message_protocol": "JDBC",
      "adapter_engine": "af.pmp.company.local",
      "last_changed_by": "PO_ADMIN",
      "last_changed_at": "2026-07-16T10:20:11+09:00"
    }
  ],
  "collected_at": "2026-07-16T10:25:00+09:00",
  "source": "DIRECTORY_API"
}
```

Detail API는 일반 Attribute와 Module을 반환하되 민감 필드는 마스킹한다.

```json
{
  "name": "password",
  "value": null,
  "sensitive": true,
  "configured": true,
  "display_value": "********"
}
```

현재 `SapChannelService.detail()`은 Directory XML에서 비밀번호를 복호화해 `password` 필드로 병합한다. 운영용 확장에서는 이 값을 프론트로 반환하지 않도록 `SensitiveValueMasker` 경계를 추가해야 한다.

## 12. 기능 2 — ICO Inventory와 Topology

### 12.1 실제 SAP 호출

| 항목 | 값 |
|---|---|
| 방식 | SOAP 1.1 |
| 기본 WSDL | `/IntegratedConfigurationInService/IntegratedConfigurationInImplBean?wsdl` |
| PO 7.5 후보 | `/IntegratedConfiguration750InService/IntegratedConfiguration750InImplBean?wsdl` |
| Operation | `Query` 후 `Read` |
| Read 필수 Key | Sender Component, Sender Interface Name, Interface Namespace |

시작 시 750 WSDL에 HTTP `200`이 나오고 `Query`, `Read`가 존재하면 750을 우선 사용한다. 그렇지 않으면 기본 IntegratedConfiguration 서비스를 사용한다.

Query → Read 흐름:

```text
IntegratedConfiguration Query
  -> IntegratedConfigurationID[]
  -> 50~200개씩 Batch
IntegratedConfiguration Read
  -> ICO 상세[]
  -> Channel Key 추출
  -> CommunicationChannel Read 결과와 Join
```

Read 요청의 개념 예시:

```xml
<bas:IntegratedConfigurationReadRequest xmlns:bas="http://sap.com/xi/BASIS">
  <ReadContext>User</ReadContext>
  <IntegratedConfigurationID>
    <SenderPartyID></SenderPartyID>
    <SenderComponentID>BS_ERP</SenderComponentID>
    <InterfaceName>SI_ORDER_OUT</InterfaceName>
    <InterfaceNamespace>http://company/order</InterfaceNamespace>
  </IntegratedConfigurationID>
</bas:IntegratedConfigurationReadRequest>
```

정규화 대상:

```text
sender_party / sender_component
interface_name / interface_namespace
receiver_party / receiver_component
receiver_interface_name / namespace
sender_channel_key / receiver_channel_key
quality_of_service
operation_mapping
routing_condition
parallel_routing
last_changed_by / last_changed_at
```

### 12.2 내부 REST와 Topology 응답

```http
GET /api/sap-po/inventory/icos?sid=PMP&sender_component=BS_ERP
GET /api/sap-po/topology?sid=PMP&interface_name=SI_ORDER_OUT
```

Topology는 SAP에 별도 그래프 API를 호출하는 기능이 아니다. ICO와 Channel Snapshot을 자체 DB에서 Join해 생성한다.

```json
{
  "nodes": [
    {"id":"system:BS_ERP","type":"SYSTEM","label":"BS_ERP"},
    {"id":"if:SI_ORDER_OUT","type":"INTERFACE","label":"SI_ORDER_OUT"},
    {"id":"mapping:OM_ORDER","type":"MAPPING","label":"OM_ORDER"},
    {"id":"system:BS_MES","type":"SYSTEM","label":"BS_MES"}
  ],
  "edges": [
    {"from":"system:BS_ERP","to":"if:SI_ORDER_OUT","type":"SENDS"},
    {"from":"if:SI_ORDER_OUT","to":"mapping:OM_ORDER","type":"MAPS"},
    {"from":"mapping:OM_ORDER","to":"system:BS_MES","type":"RECEIVES"}
  ]
}
```

## 13. 기능 3 — Channel Runtime Status / START / STOP

이 기능은 Directory의 `CommunicationChannel.Change`가 아니다. 런타임 제어에는 Adapter Framework의 Channel Admin Servlet을 사용한다.

### 13.1 상태 조회

```http
GET https://<po-host>:<port>/AdapterFramework/ChannelAdminServlet
    ?party=*
    &service=H00164_P
    &channel=JDBC_Sender_*
    &action=status
    &showProcessLog=false
    &showAdminHistory=true
```

지원 필터:

```text
party
service                 # Communication Component
channel
channelID               # 내부 GUID
action=start|stop|status
shortLogSize
showProcessLog=true|false
processLogSize
showAdminHistory=true|false
```

`party`, `service`, `channel`은 `*`, `?` wildcard를 사용할 수 있다. 내부 오류에서는 HTTP `503`이 반환될 수 있다. 응답 XML 구조는 실제 PO에서 다음 XSD를 내려받아 생성 모델 또는 parser test의 기준으로 사용한다.

```text
/AdapterFramework/channelAdmin/ChannelAdmin.xsd
/AdapterFramework/channelAdmin/ChannelAdmin.dtd
```

응답 정규화 예시:

```json
{
  "component_id": "H00164_P",
  "channel_id": "JDBC_Sender_DIST_HRD00409",
  "internal_channel_id": "f5ac...",
  "state": "RUNNING",
  "status_message": "Channel is running",
  "external_control": true,
  "node": "server0",
  "admin_history": [],
  "collected_at": "2026-07-16T10:30:00+09:00"
}
```

### 13.2 START / STOP

```http
POST https://<po-host>:<port>/AdapterFramework/ChannelAdminServlet
Content-Type: application/x-www-form-urlencoded

party=&service=H00164_P&channel=JDBC_Sender_DIST_HRD00409&action=stop
```

권장 백엔드 처리 순서:

```text
1. JWT Role 확인
2. 대상 채널 Directory/Runtime 조회
3. External Control 여부 확인
4. 작업 사유와 대상 Snapshot 저장
5. 채널별 제한된 동시성으로 start/stop 호출
6. 각 HTTP/XML 결과 저장
7. action=status 재조회
8. 최종 성공/실패/불일치 응답
```

PO Pulse 응답:

```json
{
  "success": false,
  "requested_action": "STOP",
  "total": 2,
  "succeeded": 1,
  "failed": 1,
  "results": [
    {"component_id":"H00164_P","channel_id":"CC_A","result":"SUCCESS","final_state":"STOPPED"},
    {"component_id":"H00164_P","channel_id":"CC_B","result":"FAILED","reason":"EXTERNAL_CONTROL_NOT_ENABLED"}
  ]
}
```

START/STOP을 위해서는 채널이 먼저 External Control 모드여야 한다. 상태 조회만 할 때는 반드시 External Control일 필요가 없다. External Control 전환은 표준 화면에서 처리하고, 공개·검증된 전환 API가 확보되기 전까지 PO Pulse에서 자동화하지 않는다.

## 14. 기능 4 — Message Metrics, Error List, Audit Log

### 14.1 WSDL부터 확정해야 하는 이유

현재 코드에는 다음 후보가 혼재한다.

```text
/MessageMonitoring/MessageMonitoringImplBean?wsdl
/AdapterMessageMonitoring/basic?wsdl
```

실제 PO 버전/Support Package에 따라 노출 Service와 Operation이 다를 수 있으므로 다음 순서로 확정한다.

```text
1. WS Navigator에서 Message Monitoring 검색
2. 후보 WSDL을 HTTPS로 저장
3. Zeep operations 출력
4. 시간범위 검색 Operation의 Request signature 출력
5. 테스트 SID에서 최근 5분, maxResults=10으로 호출
6. 성공 fixture와 SOAP Fault fixture 저장
7. 그 Operation 이름을 settings에 등록
```

예정 환경변수:

```text
SAP_PO_MESSAGE_WSDL_PATH=/AdapterMessageMonitoring/basic?wsdl
SAP_PO_MESSAGE_SEARCH_OPERATION=<실제 WSDL Operation>
SAP_PO_MESSAGE_PAGE_SIZE=200
SAP_PO_MESSAGE_WINDOW_MINUTES=5
```

### 14.2 메시지 집계 Collector

WSDL Request에 존재하는 필드만 사용한다. 아래는 내부 검색 모델이며 SOAP 필드명은 WSDL Adapter가 변환한다.

```json
{
  "from": "2026-07-16T10:00:00+09:00",
  "to": "2026-07-16T10:05:00+09:00",
  "statuses": ["SUCCESS", "ERROR", "PROCESSING", "CANCELLED"],
  "sender_component": null,
  "receiver_component": null,
  "interface_name": null,
  "interface_namespace": null,
  "channel_id": null,
  "max_results": 200,
  "cursor": null
}
```

SOAP 응답에서 정규화할 후보:

```text
message_id / message_key
status
start_time / end_time
sender_party / sender_component
receiver_party / receiver_component
interface_name / interface_namespace
channel_id
adapter_type
quality_of_service
error_category / error_code / error_text
```

집계 응답:

```json
{
  "sid": "PMP",
  "bucket_start": "2026-07-16T10:00:00+09:00",
  "bucket_minutes": 5,
  "total": 121,
  "success": 118,
  "error": 3,
  "processing": 0,
  "cancelled": 0,
  "truncated": false
}
```

`truncated=true`이면 그 bucket을 정상 집계로 확정하지 않고 더 작은 시간창으로 재수집한다.

### 14.3 Message ID 기반 Audit Log

현재 `SapAuditService`가 의도한 2단계 흐름은 다음과 같다.

```text
getMessagesByIDs(messageIds, referenceIds, correlationIds)
  -> messageKey[]
getLogEntries(messageKey, archive, maxResults, olderThan)
  -> audit entry[]
```

이 Operation 이름과 keyword signature가 실제 WSDL과 일치하는지 테스트 SID에서 먼저 검증한다.

PO Pulse 요청:

```http
GET /api/sap-po/audit-logs?sid=PMP&message_id=7f1a...
```

정규화 응답:

```json
{
  "message_id": "7f1a...",
  "entries": [
    {
      "sequence": 1,
      "timestamp": "2026-07-16T10:21:11+09:00",
      "status": "SUCCESS",
      "text": "Message received",
      "node": "server0"
    }
  ]
}
```

Payload는 목록/집계/Audit 응답에 포함하지 않는다.

## 15. 기능 5 — CPA Cache 읽기 전용 Agent

CPA API는 FastAPI가 외부에서 SOAP으로 직접 호출하는 표준 서비스가 아니다. SAP PO Java Runtime 안에 Agent를 배포하고, Agent 내부에서 SAP Java API를 호출한다.

### 15.1 PO 내부 Java 호출

개념 코드:

```java
CPAFactory factory = CPAFactory.getInstance();
CPALookupManager lookup = factory.getLookupManager();

LinkedList<Channel> channels =
    lookup.getAllCPAObjects(CPAObjectType.CHANNEL);

for (Channel channel : channels) {
    String objectId = channel.getObjectId();
    String channelName = channel.getChannelName();

    LinkedList<ModuleConfig> modules =
        lookup.getModuleConfigByChannelId(objectId);
    LinkedList<ModuleSequence> sequence =
        lookup.getModuleSequenceByChannelId(objectId);
}
```

실제 SAP Javadoc에서 해당 Support Package의 메서드 signature를 다시 확인한다. `getAllCPAObjects(CPAObjectType.CHANNEL)`는 중지 채널에 대해 `CPAChannelStoppedException`을 발생시킬 수 있으므로, CPA에 없다는 사실만으로 삭제 채널이라고 판정하지 않는다.

Runtime Routing 확인은 다음 계열을 사용한다.

```java
CPAInboundRuntimeLookupManager runtime =
    CPAFactory.getInstance().createInboundRuntimeLookupManager(
        adapterType,
        adapterNamespace,
        fromParty,
        toParty,
        fromService,
        toService,
        interfaceName,
        interfaceNamespace
    );

Binding binding = runtime.getBinding();
Channel channel = runtime.getChannel();
```

### 15.2 CPA Agent가 외부에 제공할 REST

```http
GET  /internal/cpa/v1/channels
GET  /internal/cpa/v1/channels/{object_id}/modules
POST /internal/cpa/v1/routing/resolve
GET  /internal/cpa/v1/health
```

Routing 요청:

```json
{
  "adapter_type": "REST",
  "adapter_namespace": "http://sap.com/xi/XI/System",
  "from_party": "",
  "to_party": "",
  "from_service": "BS_ERP",
  "to_service": "BS_MES",
  "interface_name": "SI_ORDER_OUT",
  "interface_namespace": "http://company/order"
}
```

응답:

```json
{
  "found": true,
  "binding": {
    "object_id": "...",
    "channel_object_id": "...",
    "mapping_class": "..."
  },
  "channel": {
    "component_id": "BS_MES",
    "channel_id": "CC_REST_MES",
    "direction": "Receiver",
    "adapter_type": "REST"
  }
}
```

CPA Agent는 Attribute를 내보낼 때 다음 변환을 반드시 수행한다.

```text
일반값       -> value 반환
Password값   -> value=null, sensitive=true, configured=true/false
Binary값     -> 기본 미반환, 필요한 경우 type/length/hash만 반환
TableData    -> 민감 열을 마스킹한 구조화 배열
```

## 16. 기능 6 — Directory ↔ CPA Diff

이 기능은 외부 SAP 호출 하나로 완성되지 않는다.

```text
Directory Collector Snapshot
  + CPA Agent Snapshot
  + ChannelAdmin Status Snapshot
  -> Canonical Key 생성
  -> 민감정보 제거 후 Hash/Diff
```

Canonical Channel Key:

```text
<sid>|<party>|<component_id>|<channel_id>
```

비교 대상:

```text
presence
direction
adapter_type / namespace
transport_protocol / message_protocol
adapter_engine
일반 adapter attributes
module sequence / module parameters
binding / mapping
```

응답:

```json
{
  "channel_key": "PMP||BS_MES|CC_REST_MES",
  "status": "MISMATCH",
  "differences": [
    {
      "path": "attributes.url",
      "directory": "https://new.example/api",
      "runtime": "https://old.example/api",
      "severity": "HIGH"
    }
  ]
}
```

Password는 Directory 값 자체를 조회할 수 없으므로 일반 Diff에서 제외한다. CPA에서 비밀값 존재 여부를 확인하더라도 `configured=true/false`만 비교한다.

## 17. 기능 7 — Snapshot, Change Detection, DEV/QA/PRD Drift

### 17.1 수집 Transaction

```text
1. collection_snapshot = RUNNING 생성
2. Directory Query/Read
3. 정규화·필수 Key Validation
4. 새 Snapshot에 전체 저장
5. 이전 COMPLETED Snapshot과 Diff
6. 현재 Snapshot을 COMPLETED로 변경
7. 최신 Snapshot Pointer 교체
```

중간 실패 시 기존 최신 Snapshot을 삭제하거나 교체하지 않는다.

### 17.2 Drift 요청

```http
GET /api/sap-po/drift?source_sid=POQ&target_sid=PMP&object_type=CHANNEL
```

응답:

```json
{
  "source_sid": "POQ",
  "target_sid": "PMP",
  "summary": {"same":320,"different":18,"missing":3,"extra":1},
  "items": []
}
```

환경별 URL/경로/사용자 Alias 같은 정상 차이는 Rule로 제외한다.

```json
{
  "object_pattern": "CC_*",
  "path": "attributes.url",
  "comparison": "HOST_ALIAS",
  "source_value_pattern": "*.qa.company.local",
  "target_value_pattern": "*.prod.company.local"
}
```

## 18. 기능 8 — Directory 설정 변경과 Change List

이 기능은 가장 마지막에 구현한다. Channel의 설계값 변경에는 `CommunicationChannelInService.Change`를 사용하고, 실행 상태 START/STOP에는 사용하지 않는다.

권장 절차:

```text
1. CommunicationChannel Read
2. 수정 전 원본 Snapshot 저장
3. 민감 Attribute를 제외한 Patch 적용
4. 변경 Preview와 영향 ICO 조회
5. 승인
6. CommunicationChannel Change
7. Change List CheckContent
8. Change List Activate 또는 사람이 Integration Directory에서 검토·활성화
9. Runtime Cache 반영 확인
10. Directory ↔ CPA Diff 재실행
```

변경 Preview 내부 요청:

```json
{
  "sid": "PMP",
  "object_type": "COMMUNICATION_CHANNEL",
  "component_id": "BS_MES",
  "channel_id": "CC_REST_MES",
  "changes": [
    {"path":"AdapterSpecificAttribute.url","new_value":"https://new.example/api"}
  ],
  "reason": "MES endpoint migration"
}
```

빈 Password Attribute를 Read 응답 그대로 Change 요청에 포함하지 않는다. 변경 API DTO는 전체 객체를 그대로 재전송하지 않고, 허용된 경로만 Patch한 뒤 WSDL 요청 객체를 생성해야 한다.

## 19. 현재 코드에 적용할 파일별 구현 위치

| 기능 | 현재/신규 파일 | 작업 |
|---|---|---|
| WSDL Discovery | `backend/app/services/sap_base.py` | Service별 WSDL path와 Operation 검사, Timeout/SSL 설정 |
| Channel Query/Read | `sap_cc_service.py` | Directory Query → Read → Normalizer 구현 |
| ICO | 신규 `sap_ico_service.py` | 750 우선 탐색, Query/Read, Channel relation 추출 |
| Runtime Status/Control | 신규 `sap_channel_runtime_service.py` | ChannelAdminServlet HTTP/XML Client |
| Message Search | 신규 `sap_message_service.py` | 실제 WSDL signature 기반 시간창 검색 |
| Audit | `sap_audit_service.py` | 실제 fixture로 messageKey/log mapping 검증 |
| CPA Client | 신규 `cpa_agent_service.py` | PO 내부 CPA Agent HTTPS Client |
| Snapshot/Diff | 신규 `snapshot_service.py`, repositories | COMPLETED Snapshot 교체와 Diff |
| Drift | 신규 `drift_service.py` | SID 간 Snapshot 비교와 허용 Rule |
| Change Governance | 신규 `change_service.py` | Preview/승인/감사/Activate 경계 |
| Router | `routers/sap_po.py` | HTTP 입력 검증과 Service 호출만 담당 |

현재 `sap_base.py`의 Service key 이름은 의미를 다시 정리해야 한다.

```text
BS       -> 실제로 CommunicationChannelInService를 가리킴: DIRECTORY_CHANNEL로 개명 권장
CC       -> /CommunicationChannelService/...: 대상 PO WSDL 검증 전 사용 금지
MONITOR  -> /MessageMonitoring/...: 실제 Message Monitoring WSDL 탐색 후 확정
```

Channel START/STOP 실연동은 `CC` SOAP Client를 연결하는 방식이 아니라 `sap_channel_runtime_service.py`에서 ChannelAdminServlet을 호출하는 방식으로 구현한다.

## 20. 완료 판정 체크리스트

각 기능은 다음 조건을 모두 만족해야 `실연동 완료`로 표시한다.

- 테스트 SID의 실제 WSDL 또는 XSD를 보관했다.
- 성공 응답과 Fault 응답 fixture가 있다.
- Request 필수값과 최대 조회 범위를 문서화했다.
- 외부 Timeout과 동시성 제한이 있다.
- 민감정보 마스킹 테스트가 있다.
- Demo 모드와 Live 모드가 명확히 분리된다.
- 빈 결과와 외부 호출 실패를 구분한다.
- FastAPI 응답이 SAP/Zeep 객체를 직접 노출하지 않는다.
- Scheduler 재실행 시 중복·누락 없이 Upsert된다.
- 운영 제어 기능은 권한·사유·감사 로그·사후 확인을 갖춘다.

## 21. 공식 확인 자료

사내망 반입 전에 아래 자료를 PDF 또는 HTML로 보관한다.

- [SAP PO Directory API](https://help.sap.com/docs/migration-guide-po/migration-guide-for-sap-process-orchestration/directory-api)
- [Controlling a Communication Channel Externally](https://help.sap.com/docs/SAP_NETWEAVER_750/0158596e99ae4f7386f5c302d343368c/4ba2862d182b63a3e10000000a42189c.html?version=7.5.27)
- [Operations on Change Lists](https://help.sap.com/docs/SAP_NETWEAVER_750/d0a0a7cb51dc40529bfcac724dd05796/48d2613e0d7d035be10000000a42189b.html)
- [CPAFactory SAP NetWeaver 7.5 Javadoc](https://help.sap.com/doc/javadocs_nw75_sps06/7.5.6/en-US/PI/com/sap/aii/af/service/administration/api/cpa/CPAFactory.html)
- [CPALookupManager SAP NetWeaver 7.5 Javadoc](https://help.sap.com/doc/javadocs_nw75_sps06/7.5.6/en-US/PI/com/sap/aii/af/service/administration/api/cpa/CPALookupManager.html)

공식 문서는 서비스의 존재와 역할을 확인하는 기준이고, 실제 대상 PO에서 내려받은 WSDL/XSD가 Request/Response 구현의 최종 기준이다.

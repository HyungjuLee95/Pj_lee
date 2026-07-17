# 구현 상태와 다음 순서

## 완료

| 기능 | Backend | Frontend | Test |
|---|---:|---:|---:|
| 시스템 코드 Parser | 완료 | I/F 화면에 적용 | 완료 |
| ERP/GMDM/업무 모듈 Registry | 완료 | Filter 제공 | API 검증 |
| 시스템별 송신/수신 I/F | 완료 | 완료 | 완료 |
| 시스템 연결 관계 | 완료 | 완료 | API 검증 |
| 5분 Collector Engine | 완료 | 상태/수동 실행 | Demo 실행 검증 |
| Watermark/Overlap/Split/Lock | 완료 | 상태 표시 | 부분 자동 검증 |
| ERP/GMDM/POP/PMP/PEP/PDP 건수 | 완료 | 완료 | API 검증 |
| 시간별 트랜잭션 | 완료 | 완료 | Build 검증 |
| 특정 I/F 크기/처리시간 | 완료 | 완료 | API 검증 |
| ERROR/LONG_RUNNING 이력 | 완료 | 완료 | 중복 검증 |
| 오류 정확 Signature Group | 완료 | 설명 포함 | 완료 |

## 실제 SAP 연결 대기

| 기능 | 이유 | 다음 입력 |
|---|---|---|
| ICO/Directory 수집 | 실제 WSDL/Endpoint 미제공 | Query/Read WSDL과 Fixture |
| Message Monitoring | SP별 Operation/Attribute 차이 | WSDL + 성공/오류/진행 XML |
| Performance Monitor | 공개 지원 Service 존재 미확인 | WS Navigator 결과/Basis 승인 |
| Channel Runtime Control | 기존 Live Method 미구현 | ChannelAdminServlet 응답 Fixture |
| CPA Cache | PO 내부 Agent 필요 | Java API/배포 승인 |

## 의도적으로 제외/연기

- Health Score: 사용자가 제외함
- 오류 Embedding/유사도: 정확 Signature 데이터가 쌓인 뒤 진행
- Payload 상시 수집: 보안/부하 때문에 제외
- Password 화면 표시/DB 저장: 제외
- NWA HTML Scraping: 비지원/취약성 때문에 제외
- PO 내부 DB 직접 조회: Basis/SAP 승인 전 제외
- 외부 Slack/Teams 알림: Incident API 검증 후 후속 연결

## 추천 다음 기능 순서

1. 실제 `AdapterMessageMonitoring` WSDL Probe와 Fixture Test
2. POP 1분 수동 Collector
3. POP 5분 Collector와 SAP 표본 Count 대조
4. PMP/PEP/PDP 순차 확대
5. 48시간 Raw 용량 측정 후 Oracle Repository 결정
6. Directory ICO 수집으로 Demo I/F Inventory 교체
7. ChannelAdminServlet Status 결합
8. Incident 알림 연결
9. CPA Cache Directory Diff
10. 충분한 오류 표본 후 유사도 Group


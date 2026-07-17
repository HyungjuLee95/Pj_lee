# 이식 검증 체크리스트

## 구조

- [ ] 기존 기능 파일을 삭제하지 않았다.
- [ ] 날짜별 Package 이름이 Import 경로와 동일하다.
- [ ] `_shared → 기능 → _integration` 순서로 복사했다.
- [ ] `.env`에 실제 Password를 Commit하지 않았다.

## Backend

- [ ] `/health`가 200이다.
- [ ] Namespace `.../HQ0001/HQ0164`가 Source/Target으로 정확히 파싱된다.
- [ ] HQ0001의 전체/송신/수신 I/F Count가 표본과 일치한다.
- [ ] 같은 Message를 두 번 저장해도 Raw와 Aggregate Count가 증가하지 않는다.
- [ ] 30분 메시지가 Incident 한 건으로 유지된다.
- [ ] 완료된 Long-running에 `resolved_at`이 생긴다.
- [ ] Raw 48시간 삭제가 Incident를 삭제하지 않는다.
- [ ] Python 3.11.7 `pytest`가 통과한다.

## Frontend

- [ ] 첫 화면이 시스템·모듈 통합 현황이다.
- [ ] 기존 통합 현황과 기존 메뉴가 남아 있다.
- [ ] Backend 연결 시 API Badge가 보인다.
- [ ] Backend 미연결 시 Hosted Demo로 전환된다.
- [ ] I/F와 시스템 코드 검색이 동작한다.
- [ ] `npm run lint`, `npm test`, `npm run build`가 통과한다.

## 실 SAP

- [ ] WSDL Operation/Input/Output을 Probe했다.
- [ ] 성공·오류·진행 XML Fixture가 있다.
- [ ] Payload를 기본 조회하지 않는다.
- [ ] POP 1분/5분 호출 부하를 기록했다.
- [ ] 결과 상한/Paging/Split 동작을 확인했다.
- [ ] UTC/KST 경계를 검증했다.
- [ ] 네 SID가 순차 실행된다.
- [ ] Basis가 CPU/Heap/DB 영향 결과를 승인했다.
- [ ] 그 후에만 Scheduler를 켰다.


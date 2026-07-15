import { StatusPill } from "../common/StatusPill";
import type { View } from "../../types/monitor";

export function FeatureView({ view, setNotice }: { view: Exclude<View, "overview" | "channels" | "control" | "hrd">; setNotice: (value: string) => void }) {
  const content = {
    messages: { eyebrow: "MESSAGE TRACKING", title: "메시지 추적", copy: "메시지 ID와 채널을 기준으로 처리 흐름과 재시도 이력을 확인합니다.", primary: "테스트 메시지 전송", stats: [["오늘 처리", "18,429"], ["성공률", "99.85%"], ["재처리 대기", "3"]] },
    audit: { eyebrow: "OBSERVABILITY", title: "Audit 로그", copy: "SAP PO messageKey를 기반으로 상세 처리 상태와 원문 로그를 추적합니다.", primary: "로그 조회", stats: [["최근 1시간", "4,812"], ["경고", "16"], ["인증 오류", "0"]] },
    oracle: { eyebrow: "DATA PIPELINE", title: "Oracle 동기화", copy: "IFS_DEF_INFO_TMP 동기화 상태와 SQLite 반영 결과를 확인합니다.", primary: "지금 동기화", stats: [["마지막 동기화", "20:38"], ["반영 레코드", "1,926"], ["다음 실행", "21:38"]] },
    workspace: { eyebrow: "WORKSPACE", title: "프로젝트 워크스페이스", copy: "인터페이스 프로젝트의 전송 상태와 담당자별 작업을 관리합니다.", primary: "워크스페이스 생성", stats: [["진행 중", "12"], ["검토 대기", "4"], ["완료", "86"]] },
    settings: { eyebrow: "CONNECTIONS", title: "연결 설정", copy: "SAP PO, Directory Service, Oracle, HANA 연결 상태와 환경 설정을 점검합니다.", primary: "연결 테스트", stats: [["SAP PO", "정상"], ["Oracle", "정상"], ["HANA", "정상"]] },
  }[view];

  return (
    <section className="workspace-view feature-view">
      <div className="view-head"><div><span className="eyebrow">{content.eyebrow}</span><h2>{content.title}</h2><p>{content.copy}</p></div><button className="primary" onClick={() => setNotice(`${content.primary} 작업을 요청했습니다.`)}>＋ {content.primary}</button></div>
      <div className="feature-stats">{content.stats.map(([label, value]) => <article key={label}><span>{label}</span><strong>{value}</strong><small>정상 범위</small></article>)}</div>
      <div className="feature-grid"><article className="panel"><div className="panel-head"><div><p>RECENT RECORDS</p><h2>최근 처리 내역</h2></div><button>전체 보기 →</button></div><div className="record-list">{["HRD00409", "ORACLE_IFS_028", "WORKSPACE_1842", "EMPLOYEE_SYNC"].map((name, index) => <div key={name}><span className="record-icon">{index + 1}</span><div><b>{name}</b><small>{index % 2 ? "PMP · Receiver" : "POQ · Sender"}</small></div><StatusPill status={index === 1 ? "Error" : "Running"} /><em>{index + 2}분 전</em></div>)}</div></article><article className="panel quick-panel"><p>QUICK ACTION</p><h2>빠른 작업</h2><button onClick={() => setNotice("연결 상태를 점검했습니다.")}><span>⌁</span><div><b>연결 상태 점검</b><small>모든 외부 시스템 Ping</small></div>→</button><button onClick={() => setNotice("운영 리포트를 생성했습니다.")}><span>≡</span><div><b>운영 리포트</b><small>오늘의 처리 결과 요약</small></div>→</button><button onClick={() => setNotice("최근 오류만 필터링했습니다.")}><span>!</span><div><b>오류만 모아보기</b><small>최근 24시간 기준</small></div>→</button></article></div>
    </section>
  );
}

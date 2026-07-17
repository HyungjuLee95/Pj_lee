"use client";

import { useEffect, useState } from "react";
import { featureApi } from "../api";
import { demoCollectors } from "../demo";
import type { CollectorStatus } from "../types";
import { FeatureHeader } from "../components/FeatureHeader";

export function CollectorStatusPage({ setNotice }: { setNotice: (value: string) => void }) {
  const [rows, setRows] = useState<CollectorStatus[]>(demoCollectors);
  const [running, setRunning] = useState(false);
  const load = () => featureApi.collectors().then((response) => setRows(response.data.length ? response.data : demoCollectors)).catch(() => setRows(demoCollectors));
  useEffect(() => { load(); }, []);
  function run() { setRunning(true); featureApi.runCollectors(["POP", "PMP", "PEP", "PDP"]).then(() => { setNotice("POP/PMP/PEP/PDP 수집을 순차 실행했습니다."); return load(); }).catch(() => setNotice("Hosted Demo에서는 수집을 시뮬레이션했습니다. 내부망 Backend 연결 후 실제 실행됩니다.")).finally(() => setRunning(false)); }
  return <section className="workspace-view new-feature-page"><FeatureHeader eyebrow="SAFE 5-MINUTE COLLECTOR" title="메시지 수집기 상태" description="Watermark, 1분 overlap, 동적 구간 분할과 SID 순차 실행으로 PO 요청 부하를 제한합니다."><button className="primary" onClick={run} disabled={running}>{running ? "수집 중…" : "4개 SID 수동 수집"}</button></FeatureHeader><div className="collector-grid">{rows.map((row) => <article key={row.sid}><div><span className="sid-tag">{row.sid}</span><strong className={row.status === "SUCCESS" ? "ok" : "bad"}>{row.status}</strong></div><dl><dt>최근 수집</dt><dd>{row.last_success_at ? new Date(row.last_success_at).toLocaleString("ko-KR") : "대기"}</dd><dt>수집 건수</dt><dd>{row.item_count.toLocaleString()}건</dd><dt>소요 시간</dt><dd>{row.elapsed_ms.toLocaleString()}ms</dd><dt>상세</dt><dd>{row.detail ?? "-"}</dd></dl></article>)}</div><div className="load-guard"><b>PO 부하 보호 기본값</b><span>5분 window</span><span>1분 overlap</span><span>page 100</span><span>최소 split 30초</span><span>Payload 미수집</span><span>동시 실행 1개</span></div></section>;
}


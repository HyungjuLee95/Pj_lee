"use client";

import { useEffect, useMemo, useState } from "react";
import { MetricCard } from "../../components/common/MetricCard";
import { featureApi } from "../api";
import { demoDashboard } from "../demo";
import type { DashboardSummary } from "../types";
import { FeatureHeader } from "../components/FeatureHeader";

const formatBytes = (value: number) => value >= 1_000_000 ? `${(value / 1_000_000).toFixed(1)} MB` : `${Math.round(value / 1_000)} KB`;
const formatDuration = (value: number) => value >= 1_000 ? `${(value / 1_000).toFixed(2)}초` : `${value}ms`;

export function OperationsDashboardPage() {
  const [data, setData] = useState<DashboardSummary>(demoDashboard);
  const [sid, setSid] = useState("");
  const [group, setGroup] = useState("");
  const [hours, setHours] = useState("24");
  const [source, setSource] = useState<"API" | "DEMO">("DEMO");

  useEffect(() => {
    const params = new URLSearchParams({ hours });
    if (sid) params.set("sid", sid);
    if (group) params.set("system_group", group);
    featureApi.dashboard(params)
      .then((response) => { setData(response.data); setSource("API"); })
      .catch(() => { setData(demoDashboard); setSource("DEMO"); });
  }, [sid, group, hours]);

  const max = useMemo(() => Math.max(...data.hourly.map((row) => row.total), 1), [data.hourly]);
  const totals = data.totals;

  return (
    <section className="workspace-view new-feature-page">
      <FeatureHeader eyebrow="NEW MONITORING · 20260716" title="시스템·모듈 통합 현황" description="ERP, GMDM, POP, PMP, PEP, PDP 실행·성공·오류 건수를 한 화면에서 확인합니다.">
        <span className={`data-source ${source.toLowerCase()}`}>{source === "API" ? "Backend API" : "Hosted Demo"}</span>
      </FeatureHeader>
      <div className="new-filter-row">
        <label><span>SID</span><select value={sid} onChange={(event) => setSid(event.target.value)}><option value="">전체</option><option>POP</option><option>PMP</option><option>PEP</option><option>PDP</option></select></label>
        <label><span>시스템/모듈</span><select value={group} onChange={(event) => setGroup(event.target.value)}><option value="">전체</option><option>ERP</option><option>GMDM</option><option>POP</option><option>PMP</option><option>PEP</option><option>PDP</option></select></label>
        <label><span>기간</span><select value={hours} onChange={(event) => setHours(event.target.value)}><option value="6">6시간</option><option value="24">24시간</option><option value="48">48시간</option><option value="168">7일</option></select></label>
      </div>
      <div className="metrics-grid new-metrics-grid">
        <MetricCard label="총 실행 건수" value={totals.total.toLocaleString()} delta={`${data.period_hours}시간 집계`} tone="blue" bars={[35, 48, 42, 56, 67, 63, 75, 72, 84, 76, 91, 88]} />
        <MetricCard label="성공" value={totals.success.toLocaleString()} delta={`${totals.total ? ((totals.success / totals.total) * 100).toFixed(2) : "0"}%`} tone="green" bars={[42, 51, 56, 49, 61, 66, 70, 75, 78, 84, 88, 92]} />
        <MetricCard label="오류" value={totals.error.toLocaleString()} delta={`미해결 ${data.open_incidents.errors ?? 0}건`} tone="red" bars={[12, 6, 18, 9, 25, 11, 16, 7, 20, 9, 13, 8]} />
        <MetricCard label="30분 이상" value={(data.open_incidents.long_running ?? 0).toLocaleString()} delta="영구 이력 저장" tone="purple" bars={[3, 2, 4, 2, 1, 3, 2, 5, 2, 3, 4, 2]} />
      </div>
      <div className="new-dashboard-grid">
        <article className="panel feature-chart-panel">
          <div className="panel-head"><div><p>HOURLY TRANSACTIONS</p><h2>시간별 트랜잭션량</h2></div><span className="soft-label">5분 집계 → 시간 합산</span></div>
          <div className="hour-bars" aria-label="시간별 총 메시지 수">
            {data.hourly.slice(-24).map((row) => <div key={row.hour} className="hour-bar-item" title={`${row.hour} · ${row.total.toLocaleString()}건`}><div className="hour-bar-track"><i style={{ height: `${Math.max(5, (row.total / max) * 100)}%` }} /></div><small>{row.hour.slice(11, 13) || row.hour.slice(0, 2)}</small></div>)}
          </div>
        </article>
        <article className="panel performance-kpis">
          <div className="panel-head"><div><p>MESSAGE PERFORMANCE</p><h2>크기·처리시간</h2></div></div>
          <dl><div><dt>평균 메시지 크기</dt><dd>{formatBytes(totals.average_size_bytes)}</dd></div><div><dt>최대 메시지 크기</dt><dd>{formatBytes(totals.max_size_bytes)}</dd></div><div><dt>평균 처리시간</dt><dd>{formatDuration(totals.average_duration_ms)}</dd></div><div><dt>최대 처리시간</dt><dd>{formatDuration(totals.max_duration_ms)}</dd></div></dl>
        </article>
      </div>
      <article className="panel module-table-panel">
        <div className="panel-head"><div><p>MODULE BREAKDOWN</p><h2>ERP/GMDM 및 업무 모듈별 현황</h2></div></div>
        <div className="data-table"><table><thead><tr><th>모듈</th><th>총건수</th><th>성공</th><th>오류</th><th>처리 중</th><th>성공률</th></tr></thead><tbody>{data.modules.map((row) => <tr key={row.module_name}><td><b>{row.module_name}</b></td><td>{row.total.toLocaleString()}</td><td className="positive-cell">{row.success.toLocaleString()}</td><td className="danger-cell">{row.error.toLocaleString()}</td><td>{row.processing.toLocaleString()}</td><td>{row.total ? ((row.success / row.total) * 100).toFixed(2) : "0"}%</td></tr>)}</tbody></table></div>
      </article>
    </section>
  );
}


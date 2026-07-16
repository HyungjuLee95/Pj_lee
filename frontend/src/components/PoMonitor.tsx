"use client";

import { useEffect, useMemo, useState } from "react";
import { fetchJson } from "../api/client";
import { MetricCard } from "./common/MetricCard";
import { StatusPill } from "./common/StatusPill";
import { FeatureView } from "./views/FeatureView";
import { HrdView } from "./views/HrdView";
import { navGroups } from "../config/navigation";
import { activity, initialChannels } from "../data/demoData";
import type { Channel, View } from "../types/monitor";
import { NewFeatureRouter, newFeatureViews } from "../NEW_Features_20260716/NewFeatureRouter";

export function PoMonitor() {
  const [view, setView] = useState<View>("system-dashboard");
  const [channels, setChannels] = useState(initialChannels);
  const [selected, setSelected] = useState<number[]>([3]);
  const [query, setQuery] = useState("");
  const [autoRefresh, setAutoRefresh] = useState(true);
  const [updatedAt, setUpdatedAt] = useState("20:44:08");
  const [notice, setNotice] = useState("모든 시스템이 연결되어 있습니다.");
  const [metrics, setMetrics] = useState({ total: 248, running: 242, messages: 18_429, errors: 27, latency: 124 });

  useEffect(() => {
    Promise.all([
      fetchJson<{ data: { channels: { total: number; running: number }; messages_today: number; error_messages: number; average_latency_ms: number } }>("/api/monitor/summary"),
      fetchJson<{ data: Array<{ id: number; component_id: string; channel_id: string; sid: string; direction: "Sender" | "Receiver"; status: Channel["status"]; latency_ms: number | null }> }>("/api/sap-po/channels/inventory"),
    ]).then(([summary, inventory]) => {
      setMetrics({ total: summary.data.channels.total, running: summary.data.channels.running, messages: summary.data.messages_today, errors: summary.data.error_messages, latency: summary.data.average_latency_ms });
      if (inventory.data.length) {
        setChannels(inventory.data.map((item) => ({ id: item.id, component: item.component_id, channel: item.channel_id, system: item.sid, direction: item.direction, status: item.status, latency: item.latency_ms == null ? "—" : `${item.latency_ms}ms`, updated: "방금 전" })));
      }
      setNotice("백엔드 API와 동기화되었습니다.");
    }).catch(() => {
      setNotice("데모 데이터로 실행 중입니다. 내부 API 연결 시 자동 동기화됩니다.");
    });
  }, []);

  const filteredChannels = useMemo(() => {
    const needle = query.trim().toLowerCase();
    if (!needle) return channels;
    return channels.filter((channel) =>
      `${channel.channel} ${channel.component} ${channel.system}`.toLowerCase().includes(needle),
    );
  }, [channels, query]);

  const setChannelState = async (status: Channel["status"]) => {
    if (!selected.length) {
      setNotice("먼저 제어할 채널을 선택해 주세요.");
      return;
    }
    const targets = channels.filter((channel) => selected.includes(channel.id));
    const bySid = Object.groupBy(targets, (channel) => channel.system);
    try {
      await Promise.all(Object.entries(bySid).map(([sid, items]) => fetchJson("/api/sap-po/channels/control", {
        method: "POST",
        body: JSON.stringify({ sid, action: status === "Running" ? "START" : "STOP", channels: (items ?? []).map((item) => ({ component_id: item.component, channel_id: item.channel })) }),
      })));
      setNotice(`${selected.length}개 채널을 ${status === "Running" ? "시작" : "중지"}했습니다.`);
    } catch {
      setNotice("API 연결이 없어 화면 상태만 변경했습니다.");
    }
    setChannels((current) => current.map((channel) => selected.includes(channel.id) ? { ...channel, status, updated: "방금 전" } : channel));
  };

  const toggleSelected = (id: number) => setSelected((current) => current.includes(id) ? current.filter((item) => item !== id) : [...current, id]);
  const currentLabel = navGroups.flatMap((group) => group.items).find((item) => item.id === view)?.label ?? "통합 현황";

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <div className="brand"><span className="brand-mark">P</span><div><b>PO PULSE</b><small>Integration Ops</small></div></div>
        <nav aria-label="주요 메뉴">
          {navGroups.map((group) => (
            <section className="nav-group" key={group.label}>
              <p>{group.label}</p>
              {group.items.map((item) => (
                <button key={item.id} className={view === item.id ? "active" : ""} onClick={() => setView(item.id)}>
                  <span className="nav-icon">{item.icon}</span>{item.label}{item.badge && <em>{item.badge}</em>}
                </button>
              ))}
            </section>
          ))}
        </nav>
        <div className="sidebar-health"><div><span className="pulse-dot" /><b>API 정상</b></div><small>Backend · 24ms</small></div>
        <button className="profile"><span>AD</span><div><b>Administrator</b><small>운영 관리자</small></div><i>⌄</i></button>
      </aside>

      <section className="content-area">
        <header className="topbar">
          <div><p>HYNIX PROJECT MANAGEMENT</p><h1>{currentLabel}</h1></div>
          <div className="top-actions">
            <label className="global-search"><span>⌕</span><input aria-label="전체 검색" placeholder="채널, I/F ID, 메시지 검색" /></label>
            <button className="icon-button" aria-label="알림">♢<i>3</i></button>
            <button className="system-chip"><span />PRODUCTION <b>⌄</b></button>
          </div>
        </header>

        <div className="page-body">
          {view === "overview" ? (
            <>
              <section className="status-strip">
                <div><span className="pulse-dot" /><b>운영 시스템 정상</b><small>{notice}</small></div>
                <div className="refresh-controls"><span>마지막 갱신 {updatedAt}</span><label><input type="checkbox" checked={autoRefresh} onChange={(event) => setAutoRefresh(event.target.checked)} /><i />자동 갱신</label><button onClick={() => { setUpdatedAt(new Date().toLocaleTimeString("ko-KR", { hour12: false })); setNotice("최신 운영 상태로 갱신했습니다."); }}>↻ 새로고침</button></div>
              </section>

              <section className="metrics-grid">
                <MetricCard label="전체 채널" value={metrics.total.toLocaleString()} delta={`● ${metrics.running} 정상`} tone="green" bars={[32, 45, 38, 56, 62, 58, 76, 68, 82, 72, 88, 78]} />
                <MetricCard label="오늘 메시지" value={metrics.messages.toLocaleString()} delta="↑ 12.4%" tone="blue" bars={[30, 48, 42, 60, 52, 72, 64, 78, 68, 84, 76, 92]} />
                <MetricCard label="오류 메시지" value={metrics.errors.toLocaleString()} delta="↓ 8.2%" tone="red" bars={[72, 66, 78, 58, 62, 48, 55, 42, 48, 36, 40, 28]} />
                <MetricCard label="평균 응답시간" value={`${metrics.latency}ms`} delta="-18ms" tone="purple" bars={[64, 62, 70, 58, 52, 56, 48, 45, 42, 36, 38, 30]} />
              </section>

              <section className="dashboard-grid">
                <article className="panel throughput-panel">
                  <div className="panel-head"><div><p>MESSAGE THROUGHPUT</p><h2>시간대별 처리량</h2></div><div className="legend"><span><i className="received" />수신</span><span><i className="success" />성공</span><button>최근 24시간⌄</button></div></div>
                  <div className="chart-wrap" aria-label="시간대별 메시지 처리량 차트">
                    <div className="y-axis"><span>4K</span><span>3K</span><span>2K</span><span>1K</span><span>0</span></div>
                    <div className="chart-stage">
                      <div className="grid-line l1" /><div className="grid-line l2" /><div className="grid-line l3" /><div className="grid-line l4" />
                      <svg viewBox="0 0 720 220" preserveAspectRatio="none" aria-hidden="true">
                        <defs><linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#4077f4" stopOpacity=".28"/><stop offset="100%" stopColor="#4077f4" stopOpacity="0"/></linearGradient></defs>
                        <path className="area" d="M0 190 C55 174 75 160 118 166 S180 128 228 146 S290 92 342 110 S410 56 462 85 S535 30 580 64 S655 38 720 22 L720 220 L0 220Z" />
                        <path className="line-received" d="M0 190 C55 174 75 160 118 166 S180 128 228 146 S290 92 342 110 S410 56 462 85 S535 30 580 64 S655 38 720 22" />
                        <path className="line-success" d="M0 198 C55 184 78 170 118 175 S182 140 228 155 S294 107 342 121 S413 70 462 99 S535 45 580 77 S658 52 720 38" />
                      </svg>
                      <div className="x-axis"><span>00</span><span>04</span><span>08</span><span>12</span><span>16</span><span>20</span><span>24</span></div>
                    </div>
                  </div>
                </article>

                <article className="panel ai-panel">
                  <div className="ai-head"><div className="ai-icon">✦</div><div><p>AI OPERATIONS INSIGHT</p><h2>운영 인사이트</h2></div><span>실시간</span></div>
                  <div className="insight primary"><span className="insight-icon">!</span><div><b>오류 패턴 감지</b><p><strong>SOAP_Sender_ORACLE_IFS</strong>에서 최근 15분간 동일한 연결 오류가 3회 발생했습니다.</p><button onClick={() => { setView("channels"); setQuery("SOAP_Sender_ORACLE_IFS"); }}>문제 채널 보기 →</button></div></div>
                  <div className="insight"><span className="insight-icon blue">↗</span><div><b>처리량 증가 예상</b><p>21:00 HRD 배치로 약 <strong>4,200건</strong>의 메시지 유입이 예상됩니다.</p></div></div>
                  <button className="ai-action" onClick={() => setNotice("AI 운영 리포트를 생성했습니다.")}>✦ AI 운영 리포트 생성</button>
                </article>

                <article className="panel channels-panel">
                  <div className="panel-head"><div><p>CHANNEL HEALTH</p><h2>주의가 필요한 채널</h2></div><button onClick={() => setView("channels")}>전체 채널 보기 →</button></div>
                  <div className="compact-list">
                    {channels.filter((channel) => channel.status !== "Running").map((channel) => <div key={channel.id}><span className={`channel-symbol ${channel.status.toLowerCase()}`}>⇄</span><div><b>{channel.channel}</b><small>{channel.component} · {channel.system}</small></div><StatusPill status={channel.status} /><span className="row-time">{channel.updated}</span></div>)}
                  </div>
                </article>

                <article className="panel activity-panel">
                  <div className="panel-head"><div><p>LIVE ACTIVITY</p><h2>최근 활동</h2></div><button onClick={() => setView("audit")}>Audit 열기 →</button></div>
                  <div className="activity-list">{activity.map((item) => <div key={item.title}><i className={item.tone} /><div><b>{item.title}</b><small>{item.meta}</small></div></div>)}</div>
                </article>
              </section>
            </>
          ) : view === "channels" || view === "control" ? (
            <section className="workspace-view">
              <div className="view-head"><div><span className="eyebrow">SAP PO OPERATIONS</span><h2>{view === "control" ? "채널 일괄 제어" : "채널 모니터"}</h2><p>PO 채널 상태와 응답 시간을 확인하고 운영 작업을 실행합니다.</p></div><div className="view-actions"><button className="secondary" onClick={() => setChannelState("Stopped")}>■ 선택 중지</button><button className="primary" onClick={() => setChannelState("Running")}>▶ 선택 시작</button></div></div>
              <div className="table-tools"><label><span>⌕</span><input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="채널명, 컴포넌트, SID 검색" /></label><div><button>상태: 전체⌄</button><button>SID: 전체⌄</button><button onClick={() => setUpdatedAt(new Date().toLocaleTimeString("ko-KR", { hour12: false }))}>↻</button></div></div>
              <div className="data-table"><table><thead><tr><th><input type="checkbox" aria-label="전체 선택" checked={selected.length === channels.length} onChange={() => setSelected(selected.length === channels.length ? [] : channels.map((channel) => channel.id))} /></th><th>채널</th><th>SID</th><th>방향</th><th>상태</th><th>응답</th><th>업데이트</th><th /></tr></thead><tbody>{filteredChannels.map((channel) => <tr key={channel.id}><td><input type="checkbox" aria-label={`${channel.channel} 선택`} checked={selected.includes(channel.id)} onChange={() => toggleSelected(channel.id)} /></td><td><div className="table-channel"><span>⇄</span><div><b>{channel.channel}</b><small>{channel.component}</small></div></div></td><td><span className="sid-tag">{channel.system}</span></td><td>{channel.direction}</td><td><StatusPill status={channel.status} /></td><td>{channel.latency}</td><td>{channel.updated}</td><td><button className="more">•••</button></td></tr>)}</tbody></table></div>
              <div className="selection-bar"><span><b>{selected.length}</b>개 채널 선택됨</span><p>{notice}</p><button onClick={() => setSelected([])}>선택 해제</button></div>
            </section>
          ) : newFeatureViews.includes(view) ? (
            <NewFeatureRouter view={view} setNotice={setNotice} />
          ) : view === "hrd" ? (
            <HrdView setNotice={setNotice} />
          ) : (
            <FeatureView view={view} setNotice={setNotice} />
          )}
        </div>
      </section>
    </main>
  );
}

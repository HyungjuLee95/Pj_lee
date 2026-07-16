"use client";

import { FormEvent, useState } from "react";
import { featureApi } from "../api";
import { demoPerformance } from "../demo";
import type { PerformanceRow } from "../types";
import { FeatureHeader } from "../components/FeatureHeader";

const bytes = (value: number) => value > 1_000_000 ? `${(value / 1_000_000).toFixed(2)} MB` : `${Math.round(value / 1_000)} KB`;
const duration = (value: number) => value > 1_000 ? `${(value / 1_000).toFixed(2)}초` : `${value}ms`;

export function PerformanceAnalysisPage() {
  const [query, setQuery] = useState("");
  const [systemCode, setSystemCode] = useState("");
  const [rows, setRows] = useState<PerformanceRow[]>(demoPerformance);
  const [source, setSource] = useState<"API" | "DEMO">("DEMO");
  function search(event: FormEvent) {
    event.preventDefault();
    const params = new URLSearchParams({ hours: "24" });
    if (query) params.set("interface_name", query);
    if (systemCode) params.set("system_code", systemCode);
    featureApi.performance(params).then((response) => { setRows(response.data); setSource("API"); }).catch(() => {
      setRows(demoPerformance.filter((row) => (!query || row.interface_name.toLowerCase().includes(query.toLowerCase())) && (!systemCode || row.source_system === systemCode || row.target_system === systemCode))); setSource("DEMO");
    });
  }
  return <section className="workspace-view new-feature-page"><FeatureHeader eyebrow="PERFORMANCE ANALYSIS" title="I/F별 크기·처리시간 분석" description="특정 I/F 또는 시스템 코드로 검색해 처리량, 메시지 크기와 wall-clock 처리시간을 비교합니다."><span className={`data-source ${source.toLowerCase()}`}>{source}</span></FeatureHeader><form className="performance-search" onSubmit={search}><label><span>I/F 검색</span><input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="IF_ERP_GMDM" /></label><label><span>시스템 코드</span><input value={systemCode} onChange={(event) => setSystemCode(event.target.value.toUpperCase())} placeholder="HQ0001" /></label><button className="primary">조회</button></form><div className="data-table new-data-table"><table><thead><tr><th>SID / I/F</th><th>경로</th><th>총건수</th><th>오류</th><th>평균/최대 크기</th><th>평균/최대 처리시간</th></tr></thead><tbody>{rows.map((row) => <tr key={`${row.sid}-${row.interface_name}`}><td><span className="sid-tag">{row.sid}</span><div className="stacked-cell"><b>{row.interface_name}</b><small>{row.module_name}</small></div></td><td>{row.source_system} → {row.target_system}</td><td>{row.total.toLocaleString()}</td><td className="danger-cell">{row.error.toLocaleString()}</td><td>{bytes(row.average_size_bytes)}<small className="subvalue">max {bytes(row.max_size_bytes)}</small></td><td>{duration(row.average_duration_ms)}<small className="subvalue">max {duration(row.max_duration_ms)}</small></td></tr>)}</tbody></table></div><p className="method-note">처리시간은 완료 시각 − 시작 시각의 wall-clock 기준이며 Queue·Retry 시간이 포함될 수 있습니다. 메시지 크기는 Payload를 내려받지 않고 모니터링 메타데이터만 사용합니다.</p></section>;
}


"use client";

import { FormEvent, useState } from "react";
import { featureApi } from "../api";
import { demoInterfaces } from "../demo";
import type { InterfaceRow, InterfaceSummary } from "../types";
import { FeatureHeader } from "../components/FeatureHeader";

export function NamespaceInventoryPage() {
  const [code, setCode] = useState("HQ0001");
  const [rows, setRows] = useState<InterfaceRow[]>(demoInterfaces.filter((row) => row.source_system === "HQ0001" || row.target_system === "HQ0001"));
  const [summary, setSummary] = useState<InterfaceSummary>({ system_code: "HQ0001", total_count: 4, source_count: 2, target_count: 2 });
  const [source, setSource] = useState<"API" | "DEMO">("DEMO");

  function search(event: FormEvent) {
    event.preventDefault();
    const normalized = code.trim().toUpperCase();
    const params = new URLSearchParams({ system_code: normalized });
    Promise.all([featureApi.interfaces(params), featureApi.systemSummary(params)])
      .then(([interfaces, summaries]) => {
        setRows(interfaces.data);
        setSummary(summaries.data[0] ?? { system_code: normalized, total_count: 0, source_count: 0, target_count: 0 });
        setSource("API");
      })
      .catch(() => {
        const filtered = demoInterfaces.filter((row) => row.source_system === normalized || row.target_system === normalized);
        setRows(filtered);
        setSummary({ system_code: normalized, total_count: filtered.length, source_count: filtered.filter((row) => row.source_system === normalized).length, target_count: filtered.filter((row) => row.target_system === normalized).length });
        setSource("DEMO");
      });
  }

  return (
    <section className="workspace-view new-feature-page">
      <FeatureHeader eyebrow="INTERFACE INVENTORY" title="시스템 코드·Namespace I/F 현황" description="Namespace의 마지막 시스템 코드 두 개를 Source와 Target으로 해석해 관련 인터페이스를 찾습니다."><span className={`data-source ${source.toLowerCase()}`}>{source}</span></FeatureHeader>
      <form className="namespace-search" onSubmit={search}><label><span>시스템 코드</span><input value={code} onChange={(event) => setCode(event.target.value.toUpperCase())} pattern="[A-Za-z]{2}[0-9]{4}" placeholder="HQ0001" /></label><button className="primary" type="submit">관련 I/F 조회</button><p>예: <code>.../HQ0001/HQ0164</code> → HQ0001 송신, HQ0164 수신</p></form>
      <div className="summary-cards"><article><span>관련 I/F</span><strong>{summary.total_count}</strong><small>중복 없는 전체</small></article><article><span>Source I/F</span><strong>{summary.source_count}</strong><small>{summary.system_code} → Target</small></article><article><span>Target I/F</span><strong>{summary.target_count}</strong><small>Source → {summary.system_code}</small></article></div>
      <div className="data-table new-data-table"><table><thead><tr><th>SID</th><th>인터페이스</th><th>모듈</th><th>Source</th><th>Target</th><th>Namespace</th></tr></thead><tbody>{rows.map((row) => <tr key={`${row.sid}-${row.interface_name}`}><td><span className="sid-tag">{row.sid}</span></td><td><b>{row.interface_name}</b></td><td>{row.module_name}</td><td><span className={row.source_system === summary.system_code ? "system-chip-active" : ""}>{row.source_system}</span></td><td><span className={row.target_system === summary.system_code ? "system-chip-active" : ""}>{row.target_system}</span></td><td className="namespace-cell">{row.namespace}</td></tr>)}</tbody></table></div>
    </section>
  );
}


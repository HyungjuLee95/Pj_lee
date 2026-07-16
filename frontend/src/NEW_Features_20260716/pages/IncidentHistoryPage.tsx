"use client";

import { useEffect, useState } from "react";
import { featureApi } from "../api";
import { demoIncidents } from "../demo";
import type { IncidentRow } from "../types";
import { FeatureHeader } from "../components/FeatureHeader";

export function IncidentHistoryPage() {
  const [rows, setRows] = useState<IncidentRow[]>(demoIncidents);
  const [type, setType] = useState("");
  useEffect(() => { const params = new URLSearchParams({ resolved: "false" }); if (type) params.set("incident_type", type); featureApi.incidents(params).then((response) => setRows(response.data.length ? response.data : demoIncidents.filter((row) => !type || row.incident_type === type))).catch(() => setRows(demoIncidents.filter((row) => !type || row.incident_type === type))); }, [type]);
  return <section className="workspace-view new-feature-page"><FeatureHeader eyebrow="PERMANENT INCIDENT HISTORY" title="오류·30분 이상 위험 메시지" description="48시간 Raw 보관과 분리해 희소한 위험 메시지는 I/F 기준으로 영구 보관합니다." /><div className="new-filter-row"><label><span>유형</span><select value={type} onChange={(event) => setType(event.target.value)}><option value="">전체</option><option value="ERROR">오류</option><option value="LONG_RUNNING">30분 이상</option></select></label></div><div className="incident-list">{rows.map((row) => <article key={row.incident_key}><span className={`incident-badge ${row.incident_type.toLowerCase()}`}>{row.incident_type === "ERROR" ? "ERROR" : "LONG RUN"}</span><div><b>{row.interface_name}</b><small>{row.sid} · {row.module_name} · {row.message_id}</small><p>{row.detail}</p></div><time>{row.incident_type === "LONG_RUNNING" ? `${Math.floor(row.age_seconds / 60)}분` : new Date(row.first_seen_at).toLocaleString("ko-KR")}</time></article>)}</div><p className="method-note">오류 유사도 모델은 아직 적용하지 않았습니다. 현재 단계는 URL·UUID·숫자를 치환한 정규화 Signature의 정확 일치 그룹만 제공합니다.</p></section>;
}


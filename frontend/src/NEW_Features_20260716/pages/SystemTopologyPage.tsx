"use client";

import { useEffect, useState } from "react";
import { featureApi } from "../api";
import { demoInterfaces } from "../demo";
import { FeatureHeader } from "../components/FeatureHeader";

type Edge = { source: string; target: string; interface_count: number; interfaces: string[] };

function demoEdges(): Edge[] {
  const map = new Map<string, Edge>();
  demoInterfaces.forEach((row) => {
    const key = `${row.source_system}|${row.target_system}`;
    const edge = map.get(key) ?? { source: row.source_system, target: row.target_system, interface_count: 0, interfaces: [] };
    edge.interface_count += 1; edge.interfaces.push(row.interface_name); map.set(key, edge);
  });
  return [...map.values()];
}

export function SystemTopologyPage() {
  const [edges, setEdges] = useState<Edge[]>(demoEdges());
  const [sid, setSid] = useState("");
  useEffect(() => {
    const params = new URLSearchParams(); if (sid) params.set("sid", sid);
    featureApi.topology(params).then((response) => setEdges(response.data.edges)).catch(() => setEdges(demoEdges()));
  }, [sid]);
  return <section className="workspace-view new-feature-page"><FeatureHeader eyebrow="SYSTEM TOPOLOGY" title="시스템 연결 관계" description="Source → Target 방향과 연결된 I/F 목록을 영향도 분석의 기반 데이터로 제공합니다." /><div className="new-filter-row"><label><span>SID</span><select value={sid} onChange={(event) => setSid(event.target.value)}><option value="">전체</option><option>POP</option><option>PMP</option><option>PEP</option><option>PDP</option></select></label></div><div className="topology-list">{edges.map((edge) => <article key={`${edge.source}-${edge.target}`}><span className="topology-node">{edge.source}</span><div><i>→</i><b>{edge.interface_count} I/F</b></div><span className="topology-node target">{edge.target}</span><p>{edge.interfaces.join(" · ")}</p></article>)}</div></section>;
}


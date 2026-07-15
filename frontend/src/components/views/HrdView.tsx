"use client";

import { useState } from "react";
import { apiUrl, fetchJson } from "../../api/client";
import { fallbackHrdRows } from "../../data/demoData";
import type { HrdRow } from "../../types/monitor";

export function HrdView({ setNotice }: { setNotice: (value: string) => void }) {
  const [rows, setRows] = useState(fallbackHrdRows);
  const [search, setSearch] = useState("");
  const [companies, setCompanies] = useState("");
  const [table, setTable] = useState("");
  const [loading, setLoading] = useState(false);

  const queryString = () => {
    const params = new URLSearchParams({ sid: "PMP" });
    if (search) params.set("search_ifid", search);
    companies.split(",").map((value) => value.trim()).filter(Boolean).forEach((value) => params.append("company_codes", value));
    if (table) params.append("table_names", table.trim());
    return params.toString();
  };

  const load = async () => {
    setLoading(true);
    try {
      const result = await fetchJson<{ data: HrdRow[] }>(`/api/sap-po/hrd-interfaces?${queryString()}`);
      setRows(result.data);
      setNotice(`HRD 인터페이스 ${result.data.length}건을 조회했습니다.`);
    } catch {
      const filtered = fallbackHrdRows.filter((row) => (!search || `${row.if_id} ${row.dist_if_id}`.toLowerCase().includes(search.toLowerCase())) && (!table || row.table_name.toLowerCase() === table.toLowerCase()));
      setRows(filtered);
      setNotice("API 연결이 없어 데모 데이터에서 조회했습니다.");
    } finally {
      setLoading(false);
    }
  };

  const sendTest = async (row: HrdRow) => {
    try {
      await fetchJson("/api/sap-po/send-test-message", { method: "POST", body: JSON.stringify({ if_id: row.if_id, server: "http://sap-po.internal", sid: row.sid }) });
      setNotice(`${row.if_id} 테스트 메시지를 전송했습니다.`);
    } catch {
      setNotice(`${row.if_id} 테스트 전송을 데모로 완료했습니다.`);
    }
  };

  return (
    <section className="workspace-view">
      <div className="view-head"><div><span className="eyebrow">HRD INTERFACE CATALOG</span><h2>HRD 인터페이스</h2><p>SAP PO SQL 파싱, 법인코드 Set 비교, HANA 스케줄을 결합해 조회합니다.</p></div><div className="view-actions"><a className="secondary link-button" href={apiUrl(`/api/sap-po/hrd-interfaces/excel?${queryString()}`)}>↓ 엑셀 다운로드</a><button className="primary" onClick={load}>{loading ? "조회 중…" : "⌕ 조회"}</button></div></div>
      <div className="hrd-filters"><label><span>I/F ID</span><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="HRD00409" /></label><label><span>법인코드</span><input value={companies} onChange={(event) => setCompanies(event.target.value)} placeholder="1000,2000,3000" /></label><label><span>테이블명</span><input value={table} onChange={(event) => setTable(event.target.value)} placeholder="MDM_IF_FA" /></label></div>
      <div className="data-table"><table><thead><tr><th>I/F ID</th><th>DIST 채널</th><th>테이블</th><th>법인코드</th><th>배치</th><th>하위 I/F</th><th>구분</th><th /></tr></thead><tbody>{rows.map((row) => <tr key={row.if_id}><td><b>{row.if_id}</b></td><td>{row.dist_if_id}</td><td><span className="sid-tag">{row.table_name}</span></td><td>{row.company_cd.join(", ")}</td><td>{row.batch_tm ?? "—"}</td><td>{row.dist_cnt}</td><td>{row.match_type}</td><td><button className="secondary" onClick={() => sendTest(row)}>테스트 전송</button></td></tr>)}</tbody></table></div>
      <div className="selection-bar"><span><b>{rows.length}</b>개 인터페이스</span><p>SAP PO → SQL 필터 → HANA 스케줄 순서로 결합됩니다.</p></div>
    </section>
  );
}

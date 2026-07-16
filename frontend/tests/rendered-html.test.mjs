import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";

async function render() {
  const workerUrl = new URL("../dist/server/index.js", import.meta.url);
  workerUrl.searchParams.set("test", `${process.pid}-${Date.now()}`);
  const { default: worker } = await import(workerUrl.href);
  return worker.fetch(
    new Request("http://localhost/", { headers: { accept: "text/html" } }),
    { ASSETS: { fetch: async () => new Response("Not found", { status: 404 }) } },
    { waitUntil() {}, passThroughOnException() {} },
  );
}

test("server-renders PO Pulse and the dated feature navigation", async () => {
  const response = await render();
  assert.equal(response.status, 200);
  assert.match(response.headers.get("content-type") ?? "", /^text\/html\b/i);

  const html = await response.text();
  assert.match(html, /<title>PO Pulse — SAP PO 통합 모니터링<\/title>/i);
  assert.match(html, /PO PULSE/);
  assert.match(html, /NEW MONITORING/);
  assert.match(html, /시스템·모듈 현황/);
  assert.match(html, /성능·트랜잭션/);
  assert.match(html, /위험 메시지 이력/);
  assert.match(html, /시스템 I\/F 현황/);
  assert.match(html, /ERP, GMDM, POP, PMP, PEP, PDP/);
  assert.match(html, /시간별 트랜잭션량/);
  assert.match(html, /30분 이상/);
});
test("keeps new feature routing and API boundaries explicit", async () => {
  const [router, api, navigation, demo, monitor] = await Promise.all([
    readFile(new URL("../src/NEW_Features_20260716/NewFeatureRouter.tsx", import.meta.url), "utf8"),
    readFile(new URL("../src/NEW_Features_20260716/api.ts", import.meta.url), "utf8"),
    readFile(new URL("../src/config/navigation.ts", import.meta.url), "utf8"),
    readFile(new URL("../src/NEW_Features_20260716/demo.ts", import.meta.url), "utf8"),
    readFile(new URL("../src/components/PoMonitor.tsx", import.meta.url), "utf8"),
  ]);

  for (const view of [
    "system-dashboard",
    "namespace-inventory",
    "system-topology",
    "performance-analysis",
    "incident-history",
    "collector-status",
  ]) {
    assert.match(router, new RegExp(view));
    assert.match(navigation, new RegExp(view));
  }
  assert.match(api, /\/api\/new-features\/dashboard\/summary/);
  assert.match(api, /\/api\/new-features\/collector\/run/);
  assert.match(demo, /demoDashboard/);
  assert.match(monitor, /newFeatureViews\.includes\(view\)/);
  assert.doesNotMatch(api, /localStorage|sessionStorage/);
});

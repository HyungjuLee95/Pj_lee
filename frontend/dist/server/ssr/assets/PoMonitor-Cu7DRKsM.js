import { a as require_react, o as __toESM, t as require_jsx_runtime } from "../index.js";
//#region src/api/client.ts
var import_react = /* @__PURE__ */ __toESM(require_react(), 1);
function defaultApiBase() {
	if (process.env.NEXT_PUBLIC_API_BASE_URL) return process.env.NEXT_PUBLIC_API_BASE_URL;
	if (typeof window !== "undefined") return `${window.location.protocol}//${window.location.hostname}:8000`;
	return "http://127.0.0.1:8000";
}
function apiUrl(path) {
	return `${defaultApiBase()}${path}`;
}
async function fetchJson(path, init) {
	const response = await fetch(apiUrl(path), {
		...init,
		headers: {
			"Content-Type": "application/json",
			...init?.headers
		}
	});
	if (!response.ok) throw new Error(`API request failed: ${response.status}`);
	return response.json();
}
//#endregion
//#region src/components/PoMonitor.tsx
var import_jsx_runtime = require_jsx_runtime();
var navGroups = [
	{
		label: "MONITOR",
		items: [{
			id: "overview",
			label: "통합 현황",
			icon: "⌁"
		}]
	},
	{
		label: "SAP PO",
		items: [
			{
				id: "channels",
				label: "채널 모니터",
				icon: "◫",
				badge: "24"
			},
			{
				id: "control",
				label: "채널 제어",
				icon: "↯"
			},
			{
				id: "messages",
				label: "메시지 추적",
				icon: "⇄",
				badge: "3"
			}
		]
	},
	{
		label: "INTERFACE",
		items: [
			{
				id: "hrd",
				label: "HRD 인터페이스",
				icon: "⌗"
			},
			{
				id: "audit",
				label: "Audit 로그",
				icon: "≡"
			},
			{
				id: "oracle",
				label: "Oracle 동기화",
				icon: "◉"
			}
		]
	},
	{
		label: "MANAGEMENT",
		items: [{
			id: "workspace",
			label: "워크스페이스",
			icon: "□"
		}, {
			id: "settings",
			label: "연결 설정",
			icon: "⚙"
		}]
	}
];
var initialChannels = [
	{
		id: 1,
		component: "H00164_P",
		channel: "JDBC_Sender_DIST_HRD00409",
		system: "PMP",
		direction: "Sender",
		status: "Running",
		latency: "42ms",
		updated: "방금 전"
	},
	{
		id: 2,
		component: "H00164_P",
		channel: "REST_Receiver_EMPLOYEE_SYNC",
		system: "PMP",
		direction: "Receiver",
		status: "Running",
		latency: "61ms",
		updated: "12초 전"
	},
	{
		id: 3,
		component: "H00218_Q",
		channel: "SOAP_Sender_ORACLE_IFS",
		system: "POQ",
		direction: "Sender",
		status: "Error",
		latency: "—",
		updated: "2분 전"
	},
	{
		id: 4,
		component: "H00164_P",
		channel: "FILE_Receiver_HRD_BATCH",
		system: "PMP",
		direction: "Receiver",
		status: "Stopped",
		latency: "—",
		updated: "18분 전"
	},
	{
		id: 5,
		component: "H00302_P",
		channel: "JDBC_Receiver_WORKSPACE",
		system: "PMP",
		direction: "Receiver",
		status: "Running",
		latency: "87ms",
		updated: "1분 전"
	}
];
var activity = [
	{
		tone: "green",
		title: "HRD 배치 처리 완료",
		meta: "HRD00409 · 1,284건 · 20:41:12"
	},
	{
		tone: "red",
		title: "SOAP 채널 연결 실패",
		meta: "SOAP_Sender_ORACLE_IFS · 재시도 3/5"
	},
	{
		tone: "blue",
		title: "Oracle 동기화 완료",
		meta: "IFS_DEF_INFO_TMP · 20:38:04"
	},
	{
		tone: "amber",
		title: "채널 수동 중지",
		meta: "FILE_Receiver_HRD_BATCH · admin"
	}
];
function StatusPill({ status }) {
	return /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", {
		className: `status-pill ${status.toLowerCase()}`,
		children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("i", {}), {
			Running: "정상",
			Stopped: "중지",
			Error: "오류"
		}[status]]
	});
}
function MetricCard({ label, value, delta, tone, bars }) {
	return /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("article", {
		className: "metric-card",
		children: [
			/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
				className: "metric-head",
				children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: label }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("button", {
					"aria-label": `${label} 자세히`,
					children: "•••"
				})]
			}),
			/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
				className: "metric-body",
				children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("strong", { children: value }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
					className: `metric-delta ${tone}`,
					children: delta
				})]
			}),
			/* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", {
				className: `mini-bars ${tone}`,
				"aria-hidden": "true",
				children: bars.map((height, index) => /* @__PURE__ */ (0, import_jsx_runtime.jsx)("i", { style: { height: `${height}%` } }, index))
			})
		]
	});
}
function PoMonitor() {
	const [view, setView] = (0, import_react.useState)("overview");
	const [channels, setChannels] = (0, import_react.useState)(initialChannels);
	const [selected, setSelected] = (0, import_react.useState)([3]);
	const [query, setQuery] = (0, import_react.useState)("");
	const [autoRefresh, setAutoRefresh] = (0, import_react.useState)(true);
	const [updatedAt, setUpdatedAt] = (0, import_react.useState)("20:44:08");
	const [notice, setNotice] = (0, import_react.useState)("모든 시스템이 연결되어 있습니다.");
	const [metrics, setMetrics] = (0, import_react.useState)({
		total: 248,
		running: 242,
		messages: 18429,
		errors: 27,
		latency: 124
	});
	(0, import_react.useEffect)(() => {
		Promise.all([fetchJson("/api/monitor/summary"), fetchJson("/api/sap-po/channels/inventory")]).then(([summary, inventory]) => {
			setMetrics({
				total: summary.data.channels.total,
				running: summary.data.channels.running,
				messages: summary.data.messages_today,
				errors: summary.data.error_messages,
				latency: summary.data.average_latency_ms
			});
			if (inventory.data.length) setChannels(inventory.data.map((item) => ({
				id: item.id,
				component: item.component_id,
				channel: item.channel_id,
				system: item.sid,
				direction: item.direction,
				status: item.status,
				latency: item.latency_ms == null ? "—" : `${item.latency_ms}ms`,
				updated: "방금 전"
			})));
			setNotice("백엔드 API와 동기화되었습니다.");
		}).catch(() => {
			setNotice("데모 데이터로 실행 중입니다. 내부 API 연결 시 자동 동기화됩니다.");
		});
	}, []);
	const filteredChannels = (0, import_react.useMemo)(() => {
		const needle = query.trim().toLowerCase();
		if (!needle) return channels;
		return channels.filter((channel) => `${channel.channel} ${channel.component} ${channel.system}`.toLowerCase().includes(needle));
	}, [channels, query]);
	const setChannelState = async (status) => {
		if (!selected.length) {
			setNotice("먼저 제어할 채널을 선택해 주세요.");
			return;
		}
		const targets = channels.filter((channel) => selected.includes(channel.id));
		const bySid = Object.groupBy(targets, (channel) => channel.system);
		try {
			await Promise.all(Object.entries(bySid).map(([sid, items]) => fetchJson("/api/sap-po/channels/control", {
				method: "POST",
				body: JSON.stringify({
					sid,
					action: status === "Running" ? "START" : "STOP",
					channels: (items ?? []).map((item) => ({
						component_id: item.component,
						channel_id: item.channel
					}))
				})
			})));
			setNotice(`${selected.length}개 채널을 ${status === "Running" ? "시작" : "중지"}했습니다.`);
		} catch {
			setNotice("API 연결이 없어 화면 상태만 변경했습니다.");
		}
		setChannels((current) => current.map((channel) => selected.includes(channel.id) ? {
			...channel,
			status,
			updated: "방금 전"
		} : channel));
	};
	const toggleSelected = (id) => setSelected((current) => current.includes(id) ? current.filter((item) => item !== id) : [...current, id]);
	const currentLabel = navGroups.flatMap((group) => group.items).find((item) => item.id === view)?.label ?? "통합 현황";
	return /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("main", {
		className: "app-shell",
		children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("aside", {
			className: "sidebar",
			children: [
				/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
					className: "brand",
					children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
						className: "brand-mark",
						children: "P"
					}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("b", { children: "PO PULSE" }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("small", { children: "Integration Ops" })] })]
				}),
				/* @__PURE__ */ (0, import_jsx_runtime.jsx)("nav", {
					"aria-label": "주요 메뉴",
					children: navGroups.map((group) => /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("section", {
						className: "nav-group",
						children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", { children: group.label }), group.items.map((item) => /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("button", {
							className: view === item.id ? "active" : "",
							onClick: () => setView(item.id),
							children: [
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
									className: "nav-icon",
									children: item.icon
								}),
								item.label,
								item.badge && /* @__PURE__ */ (0, import_jsx_runtime.jsx)("em", { children: item.badge })
							]
						}, item.id))]
					}, group.label))
				}),
				/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
					className: "sidebar-health",
					children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "pulse-dot" }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("b", { children: "API 정상" })] }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("small", { children: "Backend · 24ms" })]
				}),
				/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("button", {
					className: "profile",
					children: [
						/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: "AD" }),
						/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("b", { children: "Administrator" }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("small", { children: "운영 관리자" })] }),
						/* @__PURE__ */ (0, import_jsx_runtime.jsx)("i", { children: "⌄" })
					]
				})
			]
		}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("section", {
			className: "content-area",
			children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("header", {
				className: "topbar",
				children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", { children: "HYNIX PROJECT MANAGEMENT" }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("h1", { children: currentLabel })] }), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
					className: "top-actions",
					children: [
						/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("label", {
							className: "global-search",
							children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: "⌕" }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("input", {
								"aria-label": "전체 검색",
								placeholder: "채널, I/F ID, 메시지 검색"
							})]
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("button", {
							className: "icon-button",
							"aria-label": "알림",
							children: ["♢", /* @__PURE__ */ (0, import_jsx_runtime.jsx)("i", { children: "3" })]
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("button", {
							className: "system-chip",
							children: [
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {}),
								"PRODUCTION ",
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("b", { children: "⌄" })
							]
						})
					]
				})]
			}), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", {
				className: "page-body",
				children: view === "overview" ? /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(import_jsx_runtime.Fragment, { children: [
					/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("section", {
						className: "status-strip",
						children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [
							/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "pulse-dot" }),
							/* @__PURE__ */ (0, import_jsx_runtime.jsx)("b", { children: "운영 시스템 정상" }),
							/* @__PURE__ */ (0, import_jsx_runtime.jsx)("small", { children: notice })
						] }), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
							className: "refresh-controls",
							children: [
								/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", { children: ["마지막 갱신 ", updatedAt] }),
								/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("label", { children: [
									/* @__PURE__ */ (0, import_jsx_runtime.jsx)("input", {
										type: "checkbox",
										checked: autoRefresh,
										onChange: (event) => setAutoRefresh(event.target.checked)
									}),
									/* @__PURE__ */ (0, import_jsx_runtime.jsx)("i", {}),
									"자동 갱신"
								] }),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("button", {
									onClick: () => {
										setUpdatedAt((/* @__PURE__ */ new Date()).toLocaleTimeString("ko-KR", { hour12: false }));
										setNotice("최신 운영 상태로 갱신했습니다.");
									},
									children: "↻ 새로고침"
								})
							]
						})]
					}),
					/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("section", {
						className: "metrics-grid",
						children: [
							/* @__PURE__ */ (0, import_jsx_runtime.jsx)(MetricCard, {
								label: "전체 채널",
								value: metrics.total.toLocaleString(),
								delta: `● ${metrics.running} 정상`,
								tone: "green",
								bars: [
									32,
									45,
									38,
									56,
									62,
									58,
									76,
									68,
									82,
									72,
									88,
									78
								]
							}),
							/* @__PURE__ */ (0, import_jsx_runtime.jsx)(MetricCard, {
								label: "오늘 메시지",
								value: metrics.messages.toLocaleString(),
								delta: "↑ 12.4%",
								tone: "blue",
								bars: [
									30,
									48,
									42,
									60,
									52,
									72,
									64,
									78,
									68,
									84,
									76,
									92
								]
							}),
							/* @__PURE__ */ (0, import_jsx_runtime.jsx)(MetricCard, {
								label: "오류 메시지",
								value: metrics.errors.toLocaleString(),
								delta: "↓ 8.2%",
								tone: "red",
								bars: [
									72,
									66,
									78,
									58,
									62,
									48,
									55,
									42,
									48,
									36,
									40,
									28
								]
							}),
							/* @__PURE__ */ (0, import_jsx_runtime.jsx)(MetricCard, {
								label: "평균 응답시간",
								value: `${metrics.latency}ms`,
								delta: "-18ms",
								tone: "purple",
								bars: [
									64,
									62,
									70,
									58,
									52,
									56,
									48,
									45,
									42,
									36,
									38,
									30
								]
							})
						]
					}),
					/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("section", {
						className: "dashboard-grid",
						children: [
							/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("article", {
								className: "panel throughput-panel",
								children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
									className: "panel-head",
									children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", { children: "MESSAGE THROUGHPUT" }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("h2", { children: "시간대별 처리량" })] }), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
										className: "legend",
										children: [
											/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("i", { className: "received" }), "수신"] }),
											/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("i", { className: "success" }), "성공"] }),
											/* @__PURE__ */ (0, import_jsx_runtime.jsx)("button", { children: "최근 24시간⌄" })
										]
									})]
								}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
									className: "chart-wrap",
									"aria-label": "시간대별 메시지 처리량 차트",
									children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
										className: "y-axis",
										children: [
											/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: "4K" }),
											/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: "3K" }),
											/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: "2K" }),
											/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: "1K" }),
											/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: "0" })
										]
									}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
										className: "chart-stage",
										children: [
											/* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", { className: "grid-line l1" }),
											/* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", { className: "grid-line l2" }),
											/* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", { className: "grid-line l3" }),
											/* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", { className: "grid-line l4" }),
											/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("svg", {
												viewBox: "0 0 720 220",
												preserveAspectRatio: "none",
												"aria-hidden": "true",
												children: [
													/* @__PURE__ */ (0, import_jsx_runtime.jsx)("defs", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("linearGradient", {
														id: "area",
														x1: "0",
														y1: "0",
														x2: "0",
														y2: "1",
														children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("stop", {
															offset: "0%",
															stopColor: "#4077f4",
															stopOpacity: ".28"
														}), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("stop", {
															offset: "100%",
															stopColor: "#4077f4",
															stopOpacity: "0"
														})]
													}) }),
													/* @__PURE__ */ (0, import_jsx_runtime.jsx)("path", {
														className: "area",
														d: "M0 190 C55 174 75 160 118 166 S180 128 228 146 S290 92 342 110 S410 56 462 85 S535 30 580 64 S655 38 720 22 L720 220 L0 220Z"
													}),
													/* @__PURE__ */ (0, import_jsx_runtime.jsx)("path", {
														className: "line-received",
														d: "M0 190 C55 174 75 160 118 166 S180 128 228 146 S290 92 342 110 S410 56 462 85 S535 30 580 64 S655 38 720 22"
													}),
													/* @__PURE__ */ (0, import_jsx_runtime.jsx)("path", {
														className: "line-success",
														d: "M0 198 C55 184 78 170 118 175 S182 140 228 155 S294 107 342 121 S413 70 462 99 S535 45 580 77 S658 52 720 38"
													})
												]
											}),
											/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
												className: "x-axis",
												children: [
													/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: "00" }),
													/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: "04" }),
													/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: "08" }),
													/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: "12" }),
													/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: "16" }),
													/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: "20" }),
													/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: "24" })
												]
											})
										]
									})]
								})]
							}),
							/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("article", {
								className: "panel ai-panel",
								children: [
									/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
										className: "ai-head",
										children: [
											/* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", {
												className: "ai-icon",
												children: "✦"
											}),
											/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", { children: "AI OPERATIONS INSIGHT" }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("h2", { children: "운영 인사이트" })] }),
											/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: "실시간" })
										]
									}),
									/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
										className: "insight primary",
										children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
											className: "insight-icon",
											children: "!"
										}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [
											/* @__PURE__ */ (0, import_jsx_runtime.jsx)("b", { children: "오류 패턴 감지" }),
											/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("p", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("strong", { children: "SOAP_Sender_ORACLE_IFS" }), "에서 최근 15분간 동일한 연결 오류가 3회 발생했습니다."] }),
											/* @__PURE__ */ (0, import_jsx_runtime.jsx)("button", {
												onClick: () => {
													setView("channels");
													setQuery("SOAP_Sender_ORACLE_IFS");
												},
												children: "문제 채널 보기 →"
											})
										] })]
									}),
									/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
										className: "insight",
										children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
											className: "insight-icon blue",
											children: "↗"
										}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("b", { children: "처리량 증가 예상" }), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("p", { children: [
											"21:00 HRD 배치로 약 ",
											/* @__PURE__ */ (0, import_jsx_runtime.jsx)("strong", { children: "4,200건" }),
											"의 메시지 유입이 예상됩니다."
										] })] })]
									}),
									/* @__PURE__ */ (0, import_jsx_runtime.jsx)("button", {
										className: "ai-action",
										onClick: () => setNotice("AI 운영 리포트를 생성했습니다."),
										children: "✦ AI 운영 리포트 생성"
									})
								]
							}),
							/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("article", {
								className: "panel channels-panel",
								children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
									className: "panel-head",
									children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", { children: "CHANNEL HEALTH" }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("h2", { children: "주의가 필요한 채널" })] }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("button", {
										onClick: () => setView("channels"),
										children: "전체 채널 보기 →"
									})]
								}), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", {
									className: "compact-list",
									children: channels.filter((channel) => channel.status !== "Running").map((channel) => /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [
										/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
											className: `channel-symbol ${channel.status.toLowerCase()}`,
											children: "⇄"
										}),
										/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("b", { children: channel.channel }), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("small", { children: [
											channel.component,
											" · ",
											channel.system
										] })] }),
										/* @__PURE__ */ (0, import_jsx_runtime.jsx)(StatusPill, { status: channel.status }),
										/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
											className: "row-time",
											children: channel.updated
										})
									] }, channel.id))
								})]
							}),
							/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("article", {
								className: "panel activity-panel",
								children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
									className: "panel-head",
									children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", { children: "LIVE ACTIVITY" }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("h2", { children: "최근 활동" })] }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("button", {
										onClick: () => setView("audit"),
										children: "Audit 열기 →"
									})]
								}), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", {
									className: "activity-list",
									children: activity.map((item) => /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("i", { className: item.tone }), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("b", { children: item.title }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("small", { children: item.meta })] })] }, item.title))
								})]
							})
						]
					})
				] }) : view === "channels" || view === "control" ? /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("section", {
					className: "workspace-view",
					children: [
						/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
							className: "view-head",
							children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
									className: "eyebrow",
									children: "SAP PO OPERATIONS"
								}),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("h2", { children: view === "control" ? "채널 일괄 제어" : "채널 모니터" }),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", { children: "PO 채널 상태와 응답 시간을 확인하고 운영 작업을 실행합니다." })
							] }), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
								className: "view-actions",
								children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("button", {
									className: "secondary",
									onClick: () => setChannelState("Stopped"),
									children: "■ 선택 중지"
								}), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("button", {
									className: "primary",
									onClick: () => setChannelState("Running"),
									children: "▶ 선택 시작"
								})]
							})]
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
							className: "table-tools",
							children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("label", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: "⌕" }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("input", {
								value: query,
								onChange: (event) => setQuery(event.target.value),
								placeholder: "채널명, 컴포넌트, SID 검색"
							})] }), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("button", { children: "상태: 전체⌄" }),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("button", { children: "SID: 전체⌄" }),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("button", {
									onClick: () => setUpdatedAt((/* @__PURE__ */ new Date()).toLocaleTimeString("ko-KR", { hour12: false })),
									children: "↻"
								})
							] })]
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", {
							className: "data-table",
							children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("table", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("thead", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("tr", { children: [
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)("input", {
									type: "checkbox",
									"aria-label": "전체 선택",
									checked: selected.length === channels.length,
									onChange: () => setSelected(selected.length === channels.length ? [] : channels.map((channel) => channel.id))
								}) }),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "채널" }),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "SID" }),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "방향" }),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "상태" }),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "응답" }),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "업데이트" }),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", {})
							] }) }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("tbody", { children: filteredChannels.map((channel) => /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("tr", { children: [
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)("input", {
									type: "checkbox",
									"aria-label": `${channel.channel} 선택`,
									checked: selected.includes(channel.id),
									onChange: () => toggleSelected(channel.id)
								}) }),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
									className: "table-channel",
									children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: "⇄" }), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("b", { children: channel.channel }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("small", { children: channel.component })] })]
								}) }),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
									className: "sid-tag",
									children: channel.system
								}) }),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: channel.direction }),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)(StatusPill, { status: channel.status }) }),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: channel.latency }),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: channel.updated }),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)("button", {
									className: "more",
									children: "•••"
								}) })
							] }, channel.id)) })] })
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
							className: "selection-bar",
							children: [
								/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("b", { children: selected.length }), "개 채널 선택됨"] }),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", { children: notice }),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("button", {
									onClick: () => setSelected([]),
									children: "선택 해제"
								})
							]
						})
					]
				}) : view === "hrd" ? /* @__PURE__ */ (0, import_jsx_runtime.jsx)(HrdView, { setNotice }) : /* @__PURE__ */ (0, import_jsx_runtime.jsx)(FeatureView, {
					view,
					setNotice
				})
			})]
		})]
	});
}
var fallbackHrdRows = [{
	if_id: "HRD00409",
	dist_if_id: "JDBC4_Receiver_DIST_HRD00409",
	table_name: "MDM_IF_FA",
	batch_tm: "02:00",
	company_cd: [
		"1000",
		"2000",
		"3000"
	],
	dist_cnt: 2,
	match_type: "EXTERNAL",
	sid: "PMP"
}, {
	if_id: "HRD00510",
	dist_if_id: "JDBC4_Receiver_DIST_HRD00510",
	table_name: "EMPLOYEE_IF",
	batch_tm: "03:30",
	company_cd: ["1000"],
	dist_cnt: 1,
	match_type: "INTERNAL",
	sid: "PMP"
}];
function HrdView({ setNotice }) {
	const [rows, setRows] = (0, import_react.useState)(fallbackHrdRows);
	const [search, setSearch] = (0, import_react.useState)("");
	const [companies, setCompanies] = (0, import_react.useState)("");
	const [table, setTable] = (0, import_react.useState)("");
	const [loading, setLoading] = (0, import_react.useState)(false);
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
			const result = await fetchJson(`/api/sap-po/hrd-interfaces?${queryString()}`);
			setRows(result.data);
			setNotice(`HRD 인터페이스 ${result.data.length}건을 조회했습니다.`);
		} catch {
			setRows(fallbackHrdRows.filter((row) => (!search || `${row.if_id} ${row.dist_if_id}`.toLowerCase().includes(search.toLowerCase())) && (!table || row.table_name.toLowerCase() === table.toLowerCase())));
			setNotice("API 연결이 없어 데모 데이터에서 조회했습니다.");
		} finally {
			setLoading(false);
		}
	};
	const sendTest = async (row) => {
		try {
			await fetchJson("/api/sap-po/send-test-message", {
				method: "POST",
				body: JSON.stringify({
					if_id: row.if_id,
					server: "http://sap-po.internal",
					sid: row.sid
				})
			});
			setNotice(`${row.if_id} 테스트 메시지를 전송했습니다.`);
		} catch {
			setNotice(`${row.if_id} 테스트 전송을 데모로 완료했습니다.`);
		}
	};
	return /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("section", {
		className: "workspace-view",
		children: [
			/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
				className: "view-head",
				children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [
					/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
						className: "eyebrow",
						children: "HRD INTERFACE CATALOG"
					}),
					/* @__PURE__ */ (0, import_jsx_runtime.jsx)("h2", { children: "HRD 인터페이스" }),
					/* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", { children: "SAP PO SQL 파싱, 법인코드 Set 비교, HANA 스케줄을 결합해 조회합니다." })
				] }), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
					className: "view-actions",
					children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("a", {
						className: "secondary link-button",
						href: apiUrl(`/api/sap-po/hrd-interfaces/excel?${queryString()}`),
						children: "↓ 엑셀 다운로드"
					}), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("button", {
						className: "primary",
						onClick: load,
						children: loading ? "조회 중…" : "⌕ 조회"
					})]
				})]
			}),
			/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
				className: "hrd-filters",
				children: [
					/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("label", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: "I/F ID" }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("input", {
						value: search,
						onChange: (event) => setSearch(event.target.value),
						placeholder: "HRD00409"
					})] }),
					/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("label", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: "법인코드" }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("input", {
						value: companies,
						onChange: (event) => setCompanies(event.target.value),
						placeholder: "1000,2000,3000"
					})] }),
					/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("label", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: "테이블명" }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("input", {
						value: table,
						onChange: (event) => setTable(event.target.value),
						placeholder: "MDM_IF_FA"
					})] })
				]
			}),
			/* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", {
				className: "data-table",
				children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("table", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("thead", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("tr", { children: [
					/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "I/F ID" }),
					/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "DIST 채널" }),
					/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "테이블" }),
					/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "법인코드" }),
					/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "배치" }),
					/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "하위 I/F" }),
					/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "구분" }),
					/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", {})
				] }) }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("tbody", { children: rows.map((row) => /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("tr", { children: [
					/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)("b", { children: row.if_id }) }),
					/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: row.dist_if_id }),
					/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
						className: "sid-tag",
						children: row.table_name
					}) }),
					/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: row.company_cd.join(", ") }),
					/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: row.batch_tm ?? "—" }),
					/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: row.dist_cnt }),
					/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: row.match_type }),
					/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)("button", {
						className: "secondary",
						onClick: () => sendTest(row),
						children: "테스트 전송"
					}) })
				] }, row.if_id)) })] })
			}),
			/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
				className: "selection-bar",
				children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("b", { children: rows.length }), "개 인터페이스"] }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", { children: "SAP PO → SQL 필터 → HANA 스케줄 순서로 결합됩니다." })]
			})
		]
	});
}
function FeatureView({ view, setNotice }) {
	const content = {
		hrd: {
			eyebrow: "INTERFACE CATALOG",
			title: "HRD 인터페이스",
			copy: "법인코드·테이블명·I/F ID로 HRD 인터페이스를 조회하고 엑셀로 내보냅니다.",
			primary: "엑셀 다운로드",
			stats: [
				["등록 I/F", "128"],
				["활성", "121"],
				["배치 예정", "18"]
			]
		},
		messages: {
			eyebrow: "MESSAGE TRACKING",
			title: "메시지 추적",
			copy: "메시지 ID와 채널을 기준으로 처리 흐름과 재시도 이력을 확인합니다.",
			primary: "테스트 메시지 전송",
			stats: [
				["오늘 처리", "18,429"],
				["성공률", "99.85%"],
				["재처리 대기", "3"]
			]
		},
		audit: {
			eyebrow: "OBSERVABILITY",
			title: "Audit 로그",
			copy: "SAP PO messageKey를 기반으로 상세 처리 상태와 원문 로그를 추적합니다.",
			primary: "로그 조회",
			stats: [
				["최근 1시간", "4,812"],
				["경고", "16"],
				["인증 오류", "0"]
			]
		},
		oracle: {
			eyebrow: "DATA PIPELINE",
			title: "Oracle 동기화",
			copy: "IFS_DEF_INFO_TMP 동기화 상태와 SQLite 반영 결과를 확인합니다.",
			primary: "지금 동기화",
			stats: [
				["마지막 동기화", "20:38"],
				["반영 레코드", "1,926"],
				["다음 실행", "21:38"]
			]
		},
		workspace: {
			eyebrow: "WORKSPACE",
			title: "프로젝트 워크스페이스",
			copy: "인터페이스 프로젝트의 전송 상태와 담당자별 작업을 관리합니다.",
			primary: "워크스페이스 생성",
			stats: [
				["진행 중", "12"],
				["검토 대기", "4"],
				["완료", "86"]
			]
		},
		settings: {
			eyebrow: "CONNECTIONS",
			title: "연결 설정",
			copy: "SAP PO, Directory Service, Oracle, HANA 연결 상태와 환경 설정을 점검합니다.",
			primary: "연결 테스트",
			stats: [
				["SAP PO", "정상"],
				["Oracle", "정상"],
				["HANA", "정상"]
			]
		}
	}[view];
	return /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("section", {
		className: "workspace-view feature-view",
		children: [
			/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
				className: "view-head",
				children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [
					/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
						className: "eyebrow",
						children: content.eyebrow
					}),
					/* @__PURE__ */ (0, import_jsx_runtime.jsx)("h2", { children: content.title }),
					/* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", { children: content.copy })
				] }), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("button", {
					className: "primary",
					onClick: () => setNotice(`${content.primary} 작업을 요청했습니다.`),
					children: ["＋ ", content.primary]
				})]
			}),
			/* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", {
				className: "feature-stats",
				children: content.stats.map(([label, value]) => /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("article", { children: [
					/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: label }),
					/* @__PURE__ */ (0, import_jsx_runtime.jsx)("strong", { children: value }),
					/* @__PURE__ */ (0, import_jsx_runtime.jsx)("small", { children: "정상 범위" })
				] }, label))
			}),
			/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
				className: "feature-grid",
				children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("article", {
					className: "panel",
					children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
						className: "panel-head",
						children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", { children: "RECENT RECORDS" }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("h2", { children: "최근 처리 내역" })] }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("button", { children: "전체 보기 →" })]
					}), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", {
						className: "record-list",
						children: [
							"HRD00409",
							"ORACLE_IFS_028",
							"WORKSPACE_1842",
							"EMPLOYEE_SYNC"
						].map((name, index) => /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [
							/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
								className: "record-icon",
								children: index + 1
							}),
							/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("b", { children: name }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("small", { children: index % 2 ? "PMP · Receiver" : "POQ · Sender" })] }),
							/* @__PURE__ */ (0, import_jsx_runtime.jsx)(StatusPill, { status: index === 1 ? "Error" : "Running" }),
							/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("em", { children: [index + 2, "분 전"] })
						] }, name))
					})]
				}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("article", {
					className: "panel quick-panel",
					children: [
						/* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", { children: "QUICK ACTION" }),
						/* @__PURE__ */ (0, import_jsx_runtime.jsx)("h2", { children: "빠른 작업" }),
						/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("button", {
							onClick: () => setNotice("연결 상태를 점검했습니다."),
							children: [
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: "⌁" }),
								/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("b", { children: "연결 상태 점검" }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("small", { children: "모든 외부 시스템 Ping" })] }),
								"→"
							]
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("button", {
							onClick: () => setNotice("운영 리포트를 생성했습니다."),
							children: [
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: "≡" }),
								/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("b", { children: "운영 리포트" }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("small", { children: "오늘의 처리 결과 요약" })] }),
								"→"
							]
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("button", {
							onClick: () => setNotice("최근 오류만 필터링했습니다."),
							children: [
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: "!" }),
								/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("b", { children: "오류만 모아보기" }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("small", { children: "최근 24시간 기준" })] }),
								"→"
							]
						})
					]
				})]
			})
		]
	});
}
//#endregion
export { PoMonitor };

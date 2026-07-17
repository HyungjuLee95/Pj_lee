import type { View } from "../types/monitor";
import { CollectorStatusPage } from "./pages/CollectorStatusPage";
import { IncidentHistoryPage } from "./pages/IncidentHistoryPage";
import { NamespaceInventoryPage } from "./pages/NamespaceInventoryPage";
import { OperationsDashboardPage } from "./pages/OperationsDashboardPage";
import { PerformanceAnalysisPage } from "./pages/PerformanceAnalysisPage";
import { SystemTopologyPage } from "./pages/SystemTopologyPage";

export const newFeatureViews: View[] = ["system-dashboard", "namespace-inventory", "system-topology", "performance-analysis", "incident-history", "collector-status"];

export function NewFeatureRouter({ view, setNotice }: { view: View; setNotice: (value: string) => void }) {
  if (view === "system-dashboard") return <OperationsDashboardPage />;
  if (view === "namespace-inventory") return <NamespaceInventoryPage />;
  if (view === "system-topology") return <SystemTopologyPage />;
  if (view === "performance-analysis") return <PerformanceAnalysisPage />;
  if (view === "incident-history") return <IncidentHistoryPage />;
  if (view === "collector-status") return <CollectorStatusPage setNotice={setNotice} />;
  return null;
}


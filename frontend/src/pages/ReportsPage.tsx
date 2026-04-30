import { useState } from "react";

import { Card } from "../components/common/Card";
import { EmptyState } from "../components/common/EmptyState";
import { ErrorState } from "../components/common/ErrorState";
import { SkeletonBlock } from "../components/common/SkeletonBlock";
import { SeverityBadge } from "../components/common/SeverityBadge";
import { useDashboardSummary } from "../hooks/useDashboard";
import { useTransactionReport } from "../hooks/useTransactions";
import { formatDateTime } from "../lib/utils";

export const ReportsPage = () => {
  const [page, setPage] = useState(1);
  const dashboardQuery = useDashboardSummary({ page, page_size: 20 });
  const [selectedTransactionId, setSelectedTransactionId] = useState<string | undefined>(undefined);

  const candidates = dashboardQuery.data?.recent_suspicious.items ?? [];
  const activeTransactionId = selectedTransactionId ?? candidates[0]?.transaction_id;
  const reportQuery = useTransactionReport(activeTransactionId);

  if (dashboardQuery.isLoading) {
    return (
      <div className="grid gap-4 lg:grid-cols-12">
        <SkeletonBlock className="h-96 lg:col-span-4" />
        <SkeletonBlock className="h-96 lg:col-span-8" />
      </div>
    );
  }

  if (dashboardQuery.isError || !dashboardQuery.data) {
    return <ErrorState message="Unable to load report explorer." />;
  }

  if (!dashboardQuery.data.recent_suspicious.total) {
    return <EmptyState title="No suspicious cases" subtitle="Import data and review dashboard anomalies first." />;
  }

  return (
    <div className="grid gap-4 lg:grid-cols-12">
      <Card className="space-y-2 lg:col-span-4">
        <h2 className="font-heading text-lg font-semibold">Investigation Cases</h2>
        <div className="space-y-2">
          {candidates.map((item) => (
            <button
              key={item.transaction_id}
              type="button"
              onClick={() => setSelectedTransactionId(item.transaction_id)}
              className={`w-full rounded-lg border p-3 text-left text-sm transition hover:bg-slate-50 ${
                item.transaction_id === activeTransactionId ? "border-primary bg-primary/5" : "border-border"
              }`}
            >
              <div className="mb-1 flex items-center justify-between">
                <p className="font-semibold">{item.transaction_id}</p>
                <SeverityBadge value={item.anomaly_band} />
              </div>
              <p className="text-xs text-muted">{formatDateTime(item.transaction_timestamp)}</p>
            </button>
          ))}
        </div>

        <div className="border-t border-border pt-2">
          <p className="mb-2 text-xs font-medium text-muted">
            Page {dashboardQuery.data.recent_suspicious.page} of {Math.max(1, dashboardQuery.data.recent_suspicious.total_pages)} | Total{" "}
            {dashboardQuery.data.recent_suspicious.total}
          </p>
          <div className="flex gap-2">
            <button
              type="button"
              className="flex-1 rounded border border-border px-2 py-1.5 text-xs hover:bg-slate-50 disabled:opacity-40"
              disabled={page <= 1}
              onClick={() => setPage((prev) => Math.max(1, prev - 1))}
            >
              Previous
            </button>
            <button
              type="button"
              className="flex-1 rounded border border-border px-2 py-1.5 text-xs hover:bg-slate-50 disabled:opacity-40"
              disabled={page >= Math.max(1, dashboardQuery.data.recent_suspicious.total_pages)}
              onClick={() => setPage((prev) => prev + 1)}
            >
              Next
            </button>
          </div>
        </div>
      </Card>

      <Card className="lg:col-span-8">
        {reportQuery.isLoading ? (
          <SkeletonBlock className="h-80" />
        ) : reportQuery.isError || !reportQuery.data ? (
          <ErrorState message="Unable to load report for selected case." />
        ) : (
          <div className="space-y-4">
            <div>
              <h2 className="font-heading text-xl font-semibold">{reportQuery.data.title}</h2>
              <p className="text-xs text-muted">
                {reportQuery.data.report_id} | Generated {formatDateTime(reportQuery.data.generated_at)}
              </p>
            </div>

            <div>
              <p className="mb-1 font-semibold">Pattern Interpretation</p>
              <p className="text-sm text-slate-700">{reportQuery.data.pattern_interpretation}</p>
            </div>

            <div>
              <p className="mb-1 font-semibold">Behavioural Signals Observed</p>
              <div className="space-y-1 text-sm text-slate-700">
                {reportQuery.data.behavioural_signals_observed.map((signal) => (
                  <p key={signal}>- {signal}</p>
                ))}
              </div>
            </div>

            <div>
              <p className="mb-1 font-semibold">Recommended Next Steps</p>
              <div className="space-y-1 text-sm text-slate-700">
                {reportQuery.data.recommended_next_steps.map((step) => (
                  <p key={step}>- {step}</p>
                ))}
              </div>
            </div>
          </div>
        )}
      </Card>
    </div>
  );
};

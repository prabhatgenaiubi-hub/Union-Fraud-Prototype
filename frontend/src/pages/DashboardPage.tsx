import { Card } from "../components/common/Card";
import { EmptyState } from "../components/common/EmptyState";
import { ErrorState } from "../components/common/ErrorState";
import { SkeletonBlock } from "../components/common/SkeletonBlock";
import { StatCard } from "../components/common/StatCard";
import { DistributionDonut } from "../components/charts/DistributionDonut";
import { HourBarChart } from "../components/charts/HourBarChart";
import { TrendLineChart } from "../components/charts/TrendLineChart";
import { useDashboardSummary } from "../hooks/useDashboard";
import { formatCurrency, formatDateTime } from "../lib/utils";

export const DashboardPage = () => {
  const summaryQuery = useDashboardSummary();

  if (summaryQuery.isLoading) {
    return (
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {Array.from({ length: 8 }).map((_, idx) => (
          <SkeletonBlock key={idx} className="h-28" />
        ))}
      </div>
    );
  }

  if (summaryQuery.isError || !summaryQuery.data) {
    return <ErrorState message="Dashboard summary endpoint failed." />;
  }

  const { kpis } = summaryQuery.data;

  return (
    <div className="space-y-4">
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        <StatCard title="Total Transactions" value={kpis.total_transactions.toLocaleString("en-IN")} subtext="Across imported records" />
        <StatCard title="High Anomaly Count" value={kpis.high_anomaly_count.toString()} subtext="Score band high/critical" />
        <StatCard title="Average Amount" value={formatCurrency(kpis.average_amount)} subtext="Transaction amount baseline" />
        <StatCard title="High Velocity Events" value={kpis.high_velocity_events.toString()} subtext="5-min / 1-hour velocity spikes" />
      </div>

      <div className="grid gap-4 xl:grid-cols-3">
        <Card className="xl:col-span-2">
          <div className="mb-3 flex items-center justify-between">
            <h2 className="font-heading text-lg font-semibold">Anomaly Trend</h2>
            <p className="text-xs text-muted">Transactions vs High anomaly profile</p>
          </div>
          <TrendLineChart data={summaryQuery.data.anomaly_trend} />
        </Card>

        <Card>
          <h2 className="mb-3 font-heading text-lg font-semibold">Transaction Hour Activity</h2>
          <HourBarChart data={summaryQuery.data.transaction_hour_distribution} />
        </Card>
      </div>

      <div className="grid gap-4 xl:grid-cols-2">
        <Card>
          <h2 className="mb-3 font-heading text-lg font-semibold">Distribution by Transaction Type</h2>
          {summaryQuery.data.transaction_type_distribution.length ? (
            <DistributionDonut data={summaryQuery.data.transaction_type_distribution} />
          ) : (
            <EmptyState title="No transaction type data" subtitle="Import records to populate this widget." />
          )}
        </Card>

        <Card>
          <h2 className="mb-3 font-heading text-lg font-semibold">Distribution by Channel</h2>
          {summaryQuery.data.transaction_channel_distribution.length ? (
            <DistributionDonut data={summaryQuery.data.transaction_channel_distribution} />
          ) : (
            <EmptyState title="No channel data" subtitle="Import records to populate this widget." />
          )}
        </Card>
      </div>

      <div className="grid gap-4 xl:grid-cols-2">
        <Card>
          <h2 className="mb-3 font-heading text-lg font-semibold">High Activity Customers</h2>
          <div className="space-y-2">
            {summaryQuery.data.high_activity_customers.map((item) => (
              <div key={item.customer_id} className="flex items-center justify-between rounded-lg border border-border p-3 text-sm">
                <div>
                  <p className="font-semibold">{item.customer_id}</p>
                  <p className="text-xs text-muted">{item.transaction_count} transactions</p>
                </div>
                <p className="font-semibold">{formatCurrency(item.total_amount)}</p>
              </div>
            ))}
          </div>
        </Card>

        <Card>
          <h2 className="mb-3 font-heading text-lg font-semibold">Recent Suspicious Behaviour</h2>
          <div className="space-y-2">
            {summaryQuery.data.recent_suspicious.items.slice(0, 8).map((item) => (
              <div key={item.transaction_id} className="rounded-lg border border-border p-3 text-sm">
                <div className="flex items-center justify-between gap-2">
                  <p className="font-semibold">{item.transaction_id}</p>
                  <p className="text-xs text-muted">Score {item.anomaly_score}</p>
                </div>
                <p className="text-xs text-muted">{formatDateTime(item.transaction_timestamp)}</p>
                <p className="mt-1 text-xs text-slate-700">
                  {item.customer_id} | {item.transaction_type} | {item.transaction_channel} | {formatCurrency(item.transaction_amount)}
                </p>
              </div>
            ))}
          </div>
        </Card>
      </div>
    </div>
  );
};

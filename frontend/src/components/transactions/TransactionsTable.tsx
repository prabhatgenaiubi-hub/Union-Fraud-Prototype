import { Link } from "react-router-dom";

import { SeverityBadge } from "../common/SeverityBadge";
import { formatCurrency, formatDateTime } from "../../lib/utils";
import type { TransactionListItem } from "../../types/api";

type Props = {
  rows: TransactionListItem[];
  sortBy: string;
  sortOrder: "asc" | "desc";
  onSort: (field: string) => void;
};

const columns = [
  { key: "transaction_timestamp", label: "Timestamp" },
  { key: "transaction_id", label: "Transaction ID" },
  { key: "customer_id", label: "Customer" },
  { key: "transaction_type", label: "Type" },
  { key: "transaction_channel", label: "Channel" },
  { key: "transaction_amount", label: "Amount" },
  { key: "anomaly_score", label: "Anomaly" },
];

export const TransactionsTable = ({ rows, sortBy, sortOrder, onSort }: Props) => {
  return (
    <div className="overflow-x-auto rounded-xl border border-border bg-surface">
      <table className="min-w-full text-left text-sm">
        <thead className="bg-slate-50 text-xs uppercase tracking-wide text-muted">
          <tr>
            {columns.map((column) => (
              <th key={column.key} className="px-4 py-3">
                <button
                  type="button"
                  className="inline-flex items-center gap-1 font-semibold"
                  onClick={() => onSort(column.key)}
                >
                  {column.label}
                  {sortBy === column.key ? (sortOrder === "asc" ? "↑" : "↓") : ""}
                </button>
              </th>
            ))}
            <th className="px-4 py-3 text-right">Action</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.transaction_id} className="border-t border-border hover:bg-slate-50/70">
              <td className="whitespace-nowrap px-4 py-3">{formatDateTime(row.transaction_timestamp)}</td>
              <td className="whitespace-nowrap px-4 py-3 font-medium">{row.transaction_id}</td>
              <td className="whitespace-nowrap px-4 py-3">{row.customer_id ?? "-"}</td>
              <td className="whitespace-nowrap px-4 py-3">{row.transaction_type ?? "-"}</td>
              <td className="whitespace-nowrap px-4 py-3">{row.transaction_channel ?? "-"}</td>
              <td className="whitespace-nowrap px-4 py-3">{formatCurrency(row.transaction_amount, row.currency ?? "INR")}</td>
              <td className="whitespace-nowrap px-4 py-3">
                <div className="flex items-center gap-2">
                  <span className="font-semibold">{row.anomaly_score}</span>
                  <SeverityBadge value={row.anomaly_band} />
                </div>
              </td>
              <td className="whitespace-nowrap px-4 py-3 text-right">
                <Link
                  to={`/transactions/${row.transaction_id}`}
                  className="rounded-lg border border-primary px-3 py-1.5 text-xs font-semibold text-primary transition hover:bg-primary hover:text-white"
                >
                  View Details
                </Link>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

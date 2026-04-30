import { useMemo, useState } from "react";

import { EmptyState } from "../components/common/EmptyState";
import { ErrorState } from "../components/common/ErrorState";
import { SkeletonBlock } from "../components/common/SkeletonBlock";
import { TransactionsFilterBar, type FilterValues } from "../components/transactions/TransactionsFilterBar";
import { TransactionsTable } from "../components/transactions/TransactionsTable";
import { useTransactions } from "../hooks/useTransactions";

export const TransactionsPage = () => {
  const [filters, setFilters] = useState<FilterValues>({});
  const [page, setPage] = useState(1);
  const [sortBy, setSortBy] = useState("transaction_timestamp");
  const [sortOrder, setSortOrder] = useState<"asc" | "desc">("desc");

  const params = useMemo(
    () => ({
      page,
      page_size: 20,
      sort_by: sortBy,
      sort_order: sortOrder,
      ...filters,
    }),
    [filters, page, sortBy, sortOrder],
  );

  const transactionsQuery = useTransactions(params);

  const handleSort = (field: string) => {
    if (field === sortBy) {
      setSortOrder((prev) => (prev === "asc" ? "desc" : "asc"));
      return;
    }
    setSortBy(field);
    setSortOrder("desc");
  };

  return (
    <div className="space-y-4">
      <TransactionsFilterBar
        initial={filters}
        onApply={(next) => {
          setFilters(next);
          setPage(1);
        }}
      />

      {transactionsQuery.isLoading ? (
        <div className="space-y-2">
          {Array.from({ length: 5 }).map((_, idx) => (
            <SkeletonBlock key={idx} className="h-14" />
          ))}
        </div>
      ) : transactionsQuery.isError ? (
        <ErrorState message="Transactions endpoint failed." />
      ) : transactionsQuery.data?.items.length ? (
        <>
          <TransactionsTable
            rows={transactionsQuery.data.items}
            sortBy={sortBy}
            sortOrder={sortOrder}
            onSort={handleSort}
          />
          <div className="flex items-center justify-between rounded-lg border border-border bg-surface px-3 py-2 text-sm">
            <p>
              Page {transactionsQuery.data.page} of {Math.max(1, transactionsQuery.data.total_pages)} | Total {" "}
              {transactionsQuery.data.total}
            </p>
            <div className="flex items-center gap-2">
              <button
                type="button"
                className="rounded border border-border px-3 py-1.5 disabled:opacity-40"
                disabled={page <= 1}
                onClick={() => setPage((prev) => Math.max(1, prev - 1))}
              >
                Previous
              </button>
              <button
                type="button"
                className="rounded border border-border px-3 py-1.5 disabled:opacity-40"
                disabled={page >= Math.max(1, transactionsQuery.data.total_pages)}
                onClick={() => setPage((prev) => prev + 1)}
              >
                Next
              </button>
            </div>
          </div>
        </>
      ) : (
        <EmptyState title="No transactions found" subtitle="Adjust filters or import dataset records." />
      )}
    </div>
  );
};

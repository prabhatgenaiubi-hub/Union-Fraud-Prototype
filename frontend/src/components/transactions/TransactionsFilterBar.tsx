import { useMemo, useState } from "react";
import { z } from "zod";

const filterSchema = z.object({
  search: z.string().optional(),
  transaction_type: z.string().optional(),
  transaction_channel: z.string().optional(),
  min_amount: z.union([z.string(), z.number()]).optional(),
  max_amount: z.union([z.string(), z.number()]).optional(),
  customer_id: z.string().optional(),
  kyc_level: z.string().optional(),
  account_type: z.string().optional(),
  transaction_hour: z.union([z.string(), z.number()]).optional(),
});

export type FilterValues = {
  search?: string;
  transaction_type?: string;
  transaction_channel?: string;
  min_amount?: number;
  max_amount?: number;
  customer_id?: string;
  kyc_level?: string;
  account_type?: string;
  transaction_hour?: number;
};

export const TransactionsFilterBar = ({
  onApply,
  initial,
}: {
  onApply: (values: FilterValues) => void;
  initial?: FilterValues;
}) => {
  const [open, setOpen] = useState(false);
  const [values, setValues] = useState<FilterValues>(initial ?? {});

  const summary = useMemo(() => {
    const pairs = Object.entries(values).filter(([, value]) => value !== undefined && value !== "");
    return pairs.length ? `${pairs.length} active filters` : "No filters applied";
  }, [values]);

  const applyFilters = () => {
    const parsed = filterSchema.safeParse(values);
    if (!parsed.success) {
      return;
    }

    const next: FilterValues = {
      ...parsed.data,
      min_amount: values.min_amount === "" || values.min_amount == null ? undefined : Number(values.min_amount),
      max_amount: values.max_amount === "" || values.max_amount == null ? undefined : Number(values.max_amount),
      transaction_hour:
        values.transaction_hour === "" || values.transaction_hour == null ? undefined : Number(values.transaction_hour),
    };
    onApply(next);
  };

  return (
    <div className="sticky top-[74px] z-[5] mb-4 rounded-xl border border-border bg-surface p-3">
      <div className="flex flex-wrap items-center gap-2">
        <input
          placeholder="Search transaction / customer / account"
          className="min-w-[220px] flex-1 rounded-lg border border-border bg-white px-3 py-2 text-sm"
          value={values.search ?? ""}
          onChange={(event) => setValues((prev) => ({ ...prev, search: event.target.value }))}
        />
        <button
          type="button"
          className="rounded-lg border border-border px-3 py-2 text-sm font-medium hover:bg-slate-50"
          onClick={() => setOpen((prev) => !prev)}
        >
          Advanced Filters
        </button>
        <button
          type="button"
          className="rounded-lg bg-primary px-3 py-2 text-sm font-semibold text-white"
          onClick={applyFilters}
        >
          Apply
        </button>
        <button
          type="button"
          className="rounded-lg border border-border px-3 py-2 text-sm font-medium hover:bg-slate-50"
          onClick={() => {
            const reset = {};
            setValues(reset);
            onApply(reset);
          }}
        >
          Reset
        </button>
        <button
          type="button"
          className="ml-auto rounded-lg border border-border px-3 py-2 text-sm font-medium text-muted"
        >
          Export View
        </button>
      </div>
      <p className="mt-2 text-xs text-muted">{summary}</p>

      {open ? (
        <div className="mt-3 grid grid-cols-1 gap-3 border-t border-border pt-3 md:grid-cols-2 xl:grid-cols-4">
          <input
            placeholder="Transaction Type"
            className="rounded-lg border border-border bg-white px-3 py-2 text-sm"
            value={values.transaction_type ?? ""}
            onChange={(event) => setValues((prev) => ({ ...prev, transaction_type: event.target.value }))}
          />
          <input
            placeholder="Transaction Channel"
            className="rounded-lg border border-border bg-white px-3 py-2 text-sm"
            value={values.transaction_channel ?? ""}
            onChange={(event) => setValues((prev) => ({ ...prev, transaction_channel: event.target.value }))}
          />
          <input
            placeholder="Min Amount"
            type="number"
            className="rounded-lg border border-border bg-white px-3 py-2 text-sm"
            value={values.min_amount ?? ""}
            onChange={(event) =>
              setValues((prev) => ({ ...prev, min_amount: Number.isNaN(event.target.valueAsNumber) ? undefined : event.target.valueAsNumber }))
            }
          />
          <input
            placeholder="Max Amount"
            type="number"
            className="rounded-lg border border-border bg-white px-3 py-2 text-sm"
            value={values.max_amount ?? ""}
            onChange={(event) =>
              setValues((prev) => ({ ...prev, max_amount: Number.isNaN(event.target.valueAsNumber) ? undefined : event.target.valueAsNumber }))
            }
          />
          <input
            placeholder="Customer ID"
            className="rounded-lg border border-border bg-white px-3 py-2 text-sm"
            value={values.customer_id ?? ""}
            onChange={(event) => setValues((prev) => ({ ...prev, customer_id: event.target.value }))}
          />
          <input
            placeholder="KYC Level"
            className="rounded-lg border border-border bg-white px-3 py-2 text-sm"
            value={values.kyc_level ?? ""}
            onChange={(event) => setValues((prev) => ({ ...prev, kyc_level: event.target.value }))}
          />
          <input
            placeholder="Account Type"
            className="rounded-lg border border-border bg-white px-3 py-2 text-sm"
            value={values.account_type ?? ""}
            onChange={(event) => setValues((prev) => ({ ...prev, account_type: event.target.value }))}
          />
          <input
            placeholder="Transaction Hour (0-23)"
            type="number"
            min={0}
            max={23}
            className="rounded-lg border border-border bg-white px-3 py-2 text-sm"
            value={values.transaction_hour ?? ""}
            onChange={(event) =>
              setValues((prev) => ({ ...prev, transaction_hour: Number.isNaN(event.target.valueAsNumber) ? undefined : event.target.valueAsNumber }))
            }
          />
        </div>
      ) : null}
    </div>
  );
};

import { SearchX } from "lucide-react";

export const EmptyState = ({ title, subtitle }: { title: string; subtitle: string }) => {
  return (
    <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-border bg-surface p-10 text-center">
      <div className="mb-3 rounded-full bg-slate-100 p-3 text-muted">
        <SearchX className="h-5 w-5" />
      </div>
      <h3 className="font-heading text-lg font-semibold">{title}</h3>
      <p className="mt-1 text-sm text-muted">{subtitle}</p>
    </div>
  );
};

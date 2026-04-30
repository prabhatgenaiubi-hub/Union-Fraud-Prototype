import { cn } from "../../lib/utils";
import type { AnomalyBand } from "../../types/api";

const styles: Record<AnomalyBand, string> = {
  low: "bg-emerald-100 text-emerald-700",
  medium: "bg-amber-100 text-amber-700",
  high: "bg-rose-100 text-rose-700",
  critical: "bg-red-100 text-red-700",
};

export const SeverityBadge = ({ value }: { value: AnomalyBand }) => {
  return (
    <span className={cn("inline-flex rounded-full px-2.5 py-1 text-xs font-semibold capitalize", styles[value])}>{value}</span>
  );
};

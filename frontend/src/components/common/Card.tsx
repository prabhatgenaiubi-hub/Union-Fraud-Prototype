import type { PropsWithChildren } from "react";

import { cn } from "../../lib/utils";

export const Card = ({ children, className }: PropsWithChildren<{ className?: string }>) => {
  return <section className={cn("rounded-xl border border-border bg-surface p-4", className)}>{children}</section>;
};

import { Activity } from "lucide-react";

import { Card } from "./Card";

export const StatCard = ({
  title,
  value,
  subtext,
}: {
  title: string;
  value: string;
  subtext: string;
}) => {
  return (
    <Card className="transition hover:-translate-y-0.5 hover:shadow-soft">
      <div className="mb-3 inline-flex rounded-lg bg-primary/10 p-2 text-primary">
        <Activity className="h-4 w-4" />
      </div>
      <p className="text-xs text-muted">{title}</p>
      <p className="mt-1 font-heading text-2xl font-bold">{value}</p>
      <p className="mt-2 text-xs text-muted">{subtext}</p>
    </Card>
  );
};

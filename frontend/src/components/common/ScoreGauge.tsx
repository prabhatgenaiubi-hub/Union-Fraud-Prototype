import { Card } from "./Card";

export const ScoreGauge = ({ score }: { score: number }) => {
  const normalized = Math.max(0, Math.min(100, score));
  return (
    <Card className="flex items-center gap-4">
      <div
        className="relative h-20 w-20 rounded-full"
        style={{
          background: `conic-gradient(var(--primary) ${normalized * 3.6}deg, #dbe4ef 0deg)`,
        }}
      >
        <div className="absolute inset-[8px] flex items-center justify-center rounded-full bg-surface font-heading text-lg font-bold">
          {normalized}
        </div>
      </div>
      <div>
        <p className="text-xs uppercase tracking-wide text-muted">Anomaly Score</p>
        <p className="font-heading text-xl font-semibold">Risk Indicator</p>
      </div>
    </Card>
  );
};

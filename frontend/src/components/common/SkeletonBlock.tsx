export const SkeletonBlock = ({ className }: { className?: string }) => {
  return <div className={`animate-pulse rounded-lg bg-slate-200 ${className ?? "h-20"}`} />;
};

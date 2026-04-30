import { AlertTriangle } from "lucide-react";

export const ErrorState = ({ message }: { message: string }) => {
  return (
    <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
      <div className="mb-1 flex items-center gap-2 font-semibold">
        <AlertTriangle className="h-4 w-4" />
        Unable to load data
      </div>
      <p>{message}</p>
    </div>
  );
};

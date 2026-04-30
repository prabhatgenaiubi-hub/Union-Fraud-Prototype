import { useQuery } from "@tanstack/react-query";

import { dashboardApi } from "../lib/api";

export const useDashboardSummary = (params?: { page?: number; page_size?: number }) => {
  return useQuery({
    queryKey: ["dashboard-summary", params?.page, params?.page_size],
    queryFn: () => dashboardApi.getSummary(params),
  });
};

import { useMutation } from "@tanstack/react-query";

import { assistantApi } from "../lib/api";

export const useAssistantExplain = () => {
  return useMutation({
    mutationFn: (payload: { transaction_id: string; question: string }) => assistantApi.explain(payload),
  });
};

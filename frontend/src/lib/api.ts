import axios from "axios";

import type {
  AssistantExplainResponse,
  CustomerMessageResponse,
  DashboardSummaryResponse,
  ExplanationResponse,
  PaginatedTransactionsResponse,
  ReportResponse,
  TransactionDetailResponse,
} from "../types/api";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api",
  timeout: 150000, // 150s to match backend LLM timeout (120s) + buffer
});

export type TransactionQueryParams = {
  page?: number;
  page_size?: number;
  search?: string;
  transaction_type?: string;
  transaction_channel?: string;
  min_amount?: number;
  max_amount?: number;
  customer_id?: string;
  kyc_level?: string;
  account_type?: string;
  transaction_hour?: number;
  sort_by?: string;
  sort_order?: "asc" | "desc";
};

export type SendVerificationPayload = {
  phone_number: string;
  channels: string[];
};

export type SendVerificationResponse = {
  transaction_id: string;
  sms?: { status: string; message: string; sid: string | null };
  whatsapp?: { status: string; message: string; sid: string | null };
  timestamp: string;
};

export const dashboardApi = {
  getSummary: async (params?: { page?: number; page_size?: number }) => {
    const { data } = await api.get<DashboardSummaryResponse>("/dashboard/summary", {
      params: { page: params?.page ?? 1, page_size: params?.page_size ?? 20 },
    });
    return data;
  },
};

export const transactionsApi = {
  getTransactions: async (params: TransactionQueryParams) => {
    const { data } = await api.get<PaginatedTransactionsResponse>("/transactions", { params });
    return data;
  },
  getTransaction: async (transactionId: string) => {
    const { data } = await api.get<TransactionDetailResponse>(`/transactions/${transactionId}`);
    return data;
  },
  getExplanation: async (transactionId: string) => {
    const { data } = await api.get<ExplanationResponse>(`/transactions/${transactionId}/explanation`);
    return data;
  },
  getReport: async (transactionId: string) => {
    const { data } = await api.get<ReportResponse>(`/transactions/${transactionId}/report`);
    return data;
  },
  getCustomerMessage: async (transactionId: string) => {
    const { data } = await api.get<CustomerMessageResponse>(`/transactions/${transactionId}/customer-message`);
    return data;
  },
  sendVerificationMessage: async (transactionId: string, payload: SendVerificationPayload) => {
    const { data } = await api.post<SendVerificationResponse>(
      `/transactions/${transactionId}/send-verification`,
      payload,
    );
    return data;
  },
};

export const assistantApi = {
  explain: async (payload: { transaction_id: string; question: string }) => {
    const { data } = await api.post<AssistantExplainResponse>("/assistant/explain", payload);
    return data;
  },
};

import { useQuery } from "@tanstack/react-query";

import { transactionsApi, type TransactionQueryParams } from "../lib/api";

export const useTransactions = (params: TransactionQueryParams) => {
  return useQuery({
    queryKey: ["transactions", params],
    queryFn: () => transactionsApi.getTransactions(params),
    placeholderData: (previousData) => previousData,
  });
};

export const useTransactionDetail = (transactionId?: string) => {
  return useQuery({
    queryKey: ["transaction", transactionId],
    queryFn: () => transactionsApi.getTransaction(transactionId as string),
    enabled: Boolean(transactionId),
  });
};

export const useTransactionExplanation = (transactionId?: string) => {
  return useQuery({
    queryKey: ["transaction-explanation", transactionId],
    queryFn: () => transactionsApi.getExplanation(transactionId as string),
    enabled: Boolean(transactionId),
  });
};

export const useTransactionReport = (transactionId?: string) => {
  return useQuery({
    queryKey: ["transaction-report", transactionId],
    queryFn: () => transactionsApi.getReport(transactionId as string),
    enabled: Boolean(transactionId),
  });
};

export const useTransactionMessages = (transactionId?: string) => {
  return useQuery({
    queryKey: ["transaction-messages", transactionId],
    queryFn: () => transactionsApi.getCustomerMessage(transactionId as string),
    enabled: Boolean(transactionId),
  });
};

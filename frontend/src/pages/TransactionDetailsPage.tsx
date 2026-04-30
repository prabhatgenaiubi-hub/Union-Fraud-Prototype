import { useMemo, useState } from "react";
import { useParams } from "react-router-dom";
import { useMutation } from "@tanstack/react-query";
import { z } from "zod";

import { Card } from "../components/common/Card";
import { EmptyState } from "../components/common/EmptyState";
import { ErrorState } from "../components/common/ErrorState";
import { ScoreGauge } from "../components/common/ScoreGauge";
import { SeverityBadge } from "../components/common/SeverityBadge";
import { SkeletonBlock } from "../components/common/SkeletonBlock";
import { useAssistantExplain } from "../hooks/useAssistant";
import {
  useTransactionDetail,
  useTransactionExplanation,
  useTransactionMessages,
  useTransactionReport,
} from "../hooks/useTransactions";
import { formatCurrency, formatDateTime, toTitle } from "../lib/utils";
import { transactionsApi } from "../lib/api";

const questionSchema = z.string().min(3).max(500);

export const TransactionDetailsPage = () => {
  const { transactionId } = useParams<{ transactionId: string }>();
  const detailQuery = useTransactionDetail(transactionId);
  const explanationQuery = useTransactionExplanation(transactionId);
  const reportQuery = useTransactionReport(transactionId);
  const messagesQuery = useTransactionMessages(transactionId);
  const assistantMutation = useAssistantExplain();

  const [activeTab, setActiveTab] = useState<"sms" | "whatsapp" | "email">("sms");
  const [question, setQuestion] = useState("Why was this transaction flagged?");
  const [phoneNumber, setPhoneNumber] = useState("");
  const [sendResult, setSendResult] = useState<{ sms?: { status: string; message: string }; whatsapp?: { status: string; message: string } } | null>(null);

  const sendVerificationMutation = useMutation({
    mutationFn: async (channels: string[]) => {
      if (!transactionId || !phoneNumber) {
        throw new Error("Phone number is required");
      }
      return transactionsApi.sendVerificationMessage(transactionId, {
        phone_number: phoneNumber,
        channels,
      });
    },
    onSuccess: (data) => {
      setSendResult({
        sms: data.sms,
        whatsapp: data.whatsapp,
      });
    },
  });

  const loading = detailQuery.isLoading || explanationQuery.isLoading || reportQuery.isLoading || messagesQuery.isLoading;
  const errored = detailQuery.isError || explanationQuery.isError || reportQuery.isError || messagesQuery.isError;

  const promptChips = useMemo(
    () => [
      "Why was this transaction flagged?",
      "Summarize the anomaly signals",
      "Compare this transaction with normal customer behaviour",
      "Draft an investigation note",
      "Prepare a customer verification message",
    ],
    [],
  );

  if (!transactionId) {
    return <EmptyState title="Missing transaction" subtitle="Open details from the Transactions page." />;
  }

  if (loading) {
    return (
      <div className="grid gap-4 lg:grid-cols-12">
        <SkeletonBlock className="h-96 lg:col-span-4" />
        <SkeletonBlock className="h-96 lg:col-span-8" />
      </div>
    );
  }

  if (errored || !detailQuery.data || !explanationQuery.data || !reportQuery.data || !messagesQuery.data) {
    return <ErrorState message="Failed to load transaction workspace." />;
  }

  const { transaction, analytics } = detailQuery.data;

  const handleAsk = () => {
    const parsed = questionSchema.safeParse(question);
    if (!parsed.success || !transactionId) return;
    assistantMutation.mutate({ transaction_id: transactionId, question: parsed.data });
  };

  return (
    <div className="grid gap-4 lg:grid-cols-12">
      <div className="space-y-4 lg:col-span-4">
        <ScoreGauge score={analytics.anomaly_score} />

        <Card>
          <div className="mb-2 flex items-center justify-between">
            <h2 className="font-heading text-lg font-semibold">Transaction Overview</h2>
            <SeverityBadge value={analytics.anomaly_band} />
          </div>
          <div className="space-y-2 text-sm">
            <p>
              <span className="text-muted">Transaction ID:</span> {transaction.transaction_id}
            </p>
            <p>
              <span className="text-muted">Timestamp:</span> {formatDateTime(transaction.transaction_timestamp)}
            </p>
            <p>
              <span className="text-muted">Amount:</span> {formatCurrency(transaction.transaction_amount, transaction.currency ?? "INR")}
            </p>
            <p>
              <span className="text-muted">Type/Channel:</span> {toTitle(transaction.transaction_type)} / {toTitle(transaction.transaction_channel)}
            </p>
          </div>
        </Card>

        <Card>
          <h2 className="mb-2 font-heading text-lg font-semibold">Account & KYC Context</h2>
          <div className="space-y-2 text-sm">
            <p>
              <span className="text-muted">Customer:</span> {transaction.customer_id}
            </p>
            <p>
              <span className="text-muted">Account Number:</span> {transaction.account_number}
            </p>
            <p>
              <span className="text-muted">Account Type:</span> {toTitle(transaction.account_type)}
            </p>
            <p>
              <span className="text-muted">KYC Level:</span> {toTitle(transaction.kyc_level)}
            </p>
            <p>
              <span className="text-muted">Account Open Days:</span> {transaction.account_open_days ?? "-"}
            </p>
          </div>
        </Card>

        <Card>
          <h2 className="mb-2 font-heading text-lg font-semibold">Velocity Indicators</h2>
          <div className="grid grid-cols-2 gap-2 text-sm">
            <div className="rounded-lg bg-slate-50 p-2">
              <p className="text-xs text-muted">Last 5m</p>
              <p className="font-semibold">{transaction.transactions_last_5_minutes ?? "-"}</p>
            </div>
            <div className="rounded-lg bg-slate-50 p-2">
              <p className="text-xs text-muted">Last 1h</p>
              <p className="font-semibold">{transaction.transactions_last_1_hour ?? "-"}</p>
            </div>
            <div className="rounded-lg bg-slate-50 p-2">
              <p className="text-xs text-muted">Last 24h</p>
              <p className="font-semibold">{transaction.transactions_last_24_hours ?? "-"}</p>
            </div>
            <div className="rounded-lg bg-slate-50 p-2">
              <p className="text-xs text-muted">Unique Beneficiaries 24h</p>
              <p className="font-semibold">{transaction.unique_beneficiaries_last_24h ?? "-"}</p>
            </div>
          </div>
        </Card>
      </div>

      <div className="space-y-4 lg:col-span-8">
        <Card>
          <h2 className="mb-2 font-heading text-lg font-semibold">Smart Risk Explanation</h2>
          <p className="text-sm text-slate-700">{explanationQuery.data.plain_english_explanation}</p>
          <div className="mt-3 space-y-2">
            {explanationQuery.data.top_reasons.map((reason) => (
              <div key={reason} className="rounded-lg border border-border bg-slate-50 p-2 text-sm">
                {reason}
              </div>
            ))}
          </div>
          <p className="mt-3 text-xs text-muted">{explanationQuery.data.severity_rationale}</p>
        </Card>

        <Card>
          <h2 className="mb-2 font-heading text-lg font-semibold">Fraud Pattern Indicators</h2>
          <div className="space-y-2 text-sm">
            {analytics.factors.map((factor) => (
              <div key={`${factor.factor}-${factor.impact}`} className="rounded-lg border border-border p-2">
                <p className="font-semibold">{factor.factor}</p>
                <p className="text-muted">{factor.detail}</p>
              </div>
            ))}
          </div>
        </Card>

        <Card>
          <h2 className="mb-2 font-heading text-lg font-semibold">Auto-generated Investigation Report</h2>
          <p className="text-sm text-muted">{reportQuery.data.report_id}</p>
          <p className="mt-2 text-sm">{reportQuery.data.analyst_review_summary}</p>
          <div className="mt-3 space-y-1 text-sm">
            {reportQuery.data.recommended_next_steps.map((step) => (
              <p key={step}>- {step}</p>
            ))}
          </div>
        </Card>

        <Card>
          <h2 className="mb-2 font-heading text-lg font-semibold">Contextual Customer Verification Message</h2>
          <div className="mb-4">
            <label className="mb-2 block text-sm font-medium">Customer Phone Number (E.164 format)</label>
            <div className="flex gap-2">
              <input
                type="tel"
                placeholder="+919876543210"
                value={phoneNumber}
                onChange={(e) => setPhoneNumber(e.target.value)}
                className="flex-1 rounded-lg border border-border px-3 py-2 text-sm"
              />
            </div>
            <p className="mt-1 text-xs text-muted">e.g., +919876543210 (country code required)</p>
          </div>

          <div className="mb-3 inline-flex rounded-lg bg-slate-100 p-1 text-xs">
            {(["sms", "whatsapp", "email"] as const).map((tab) => (
              <button
                key={tab}
                type="button"
                className={`rounded-md px-3 py-1 capitalize ${activeTab === tab ? "bg-white shadow" : "text-muted"}`}
                onClick={() => setActiveTab(tab)}
              >
                {tab}
              </button>
            ))}
          </div>

          {activeTab === "sms" ? (
            <div>
              <p className="text-sm">{messagesQuery.data.sms}</p>
              <button
                type="button"
                onClick={() => sendVerificationMutation.mutate(["sms"])}
                disabled={!phoneNumber || sendVerificationMutation.isPending}
                className="mt-3 rounded-lg bg-blue-600 px-4 py-2 text-sm text-white hover:bg-blue-700 disabled:opacity-50"
              >
                {sendVerificationMutation.isPending ? "Sending SMS..." : "Send SMS"}
              </button>
              {sendResult?.sms?.status === "success" && (
                <p className="mt-2 text-sm text-green-600">✓ {sendResult.sms.message}</p>
              )}
              {sendResult?.sms?.status === "error" && (
                <p className="mt-2 text-sm text-red-600">✗ {sendResult.sms.message}</p>
              )}
              {sendVerificationMutation.isError && !sendResult?.sms && (
                <p className="mt-2 text-sm text-red-600">✗ {sendVerificationMutation.error instanceof Error ? sendVerificationMutation.error.message : "Failed to send SMS"}</p>
              )}
            </div>
          ) : null}

          {activeTab === "whatsapp" ? (
            <div>
              <p className="text-sm">{messagesQuery.data.whatsapp}</p>
              <button
                type="button"
                onClick={() => sendVerificationMutation.mutate(["whatsapp"])}
                disabled={!phoneNumber || sendVerificationMutation.isPending}
                className="mt-3 rounded-lg bg-green-600 px-4 py-2 text-sm text-white hover:bg-green-700 disabled:opacity-50"
              >
                {sendVerificationMutation.isPending ? "Sending WhatsApp..." : "Send WhatsApp"}
              </button>
              {sendResult?.whatsapp?.status === "success" && (
                <p className="mt-2 text-sm text-green-600">✓ {sendResult.whatsapp.message}</p>
              )}
              {sendResult?.whatsapp?.status === "error" && (
                <p className="mt-2 text-sm text-red-600">✗ {sendResult.whatsapp.message}</p>
              )}
              {sendVerificationMutation.isError && !sendResult?.whatsapp && (
                <p className="mt-2 text-sm text-red-600">✗ {sendVerificationMutation.error instanceof Error ? sendVerificationMutation.error.message : "Failed to send WhatsApp"}</p>
              )}
            </div>
          ) : null}

          {activeTab === "email" ? (
            <div className="space-y-2 text-sm">
              <p className="font-semibold">{messagesQuery.data.email.subject}</p>
              <p className="whitespace-pre-line">{messagesQuery.data.email.body}</p>
              <p className="mt-2 text-xs text-muted">[Email sending to be implemented]</p>
            </div>
          ) : null}
        </Card>

        <Card>
          <h2 className="mb-2 font-heading text-lg font-semibold">Smart Alert Explanation Bot</h2>
          <div className="mb-2 flex flex-wrap gap-2">
            {promptChips.map((chip) => (
              <button
                key={chip}
                type="button"
                onClick={() => setQuestion(chip)}
                className="rounded-full border border-border px-3 py-1 text-xs hover:bg-slate-50"
              >
                {chip}
              </button>
            ))}
          </div>
          <div className="flex gap-2">
            <input
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              className="flex-1 rounded-lg border border-border px-3 py-2 text-sm"
            />
            <button 
              type="button" 
              onClick={handleAsk} 
              disabled={assistantMutation.isPending}
              className="rounded-lg bg-primary px-3 py-2 text-sm text-white hover:bg-primary-dark disabled:opacity-50"
            >
              {assistantMutation.isPending ? "Asking..." : "Ask"}
            </button>
          </div>

          {assistantMutation.isPending && (
            <div className="mt-3 rounded-lg border border-border bg-blue-50 p-3 text-sm text-blue-700">
              Loading response from assistant...
            </div>
          )}

          {assistantMutation.isError && (
            <div className="mt-3 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
              <p className="font-semibold">Error</p>
              <p className="mt-1">{assistantMutation.error instanceof Error ? assistantMutation.error.message : "Failed to get response from assistant"}</p>
            </div>
          )}

          {assistantMutation.data ? (
            <div className="mt-3 rounded-lg border border-border bg-slate-50 p-3 text-sm">
              <p className="font-semibold">Assistant Response</p>
              <p className="mt-1">{assistantMutation.data.answer}</p>
              <div className="mt-2 space-y-1 text-xs text-muted">
                {assistantMutation.data.supporting_signals.map((signal) => (
                  <p key={signal}>- {signal}</p>
                ))}
              </div>
            </div>
          ) : null}
        </Card>
      </div>
    </div>
  );
};

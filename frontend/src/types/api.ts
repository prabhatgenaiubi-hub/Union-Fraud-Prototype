export type AnomalyBand = "low" | "medium" | "high" | "critical";

export type TransactionRecord = {
  transaction_id: string;
  transaction_timestamp: string | null;
  transaction_amount: number | null;
  currency: string | null;
  transaction_type: string | null;
  transaction_channel: string | null;
  customer_id: string | null;
  account_number: string | null;
  account_type: string | null;
  account_open_days: number | null;
  kyc_level: string | null;
  customer_home_city: string | null;
  card_network: string | null;
  card_present_flag: boolean | null;
  transactions_last_5_minutes: number | null;
  transactions_last_1_hour: number | null;
  transactions_last_24_hours: number | null;
  amount_last_1_hour: number | null;
  amount_last_24_hours: number | null;
  avg_transaction_amount_30d: number | null;
  max_transaction_amount_30d: number | null;
  unique_beneficiaries_last_24h: number | null;
  new_beneficiary_added_days: number | null;
  failed_transactions_last_1h: number | null;
  login_attempts_last_1h: number | null;
  transaction_hour: number | null;
  transaction_day_of_week: string | null;
};

export type TransactionListItem = TransactionRecord & {
  anomaly_score: number;
  anomaly_band: AnomalyBand;
};

export type PaginatedTransactionsResponse = {
  items: TransactionListItem[];
  page: number;
  page_size: number;
  total: number;
  total_pages: number;
};

export type AnomalyFactor = {
  factor: string;
  detail: string;
  impact: number;
};

export type DerivedAnalytics = {
  anomaly_score: number;
  anomaly_band: AnomalyBand;
  explanation_factors: string[];
  factors: AnomalyFactor[];
  report_summary: string;
  signals_observed: Record<string, unknown>;
};

export type TransactionDetailResponse = {
  transaction: TransactionRecord;
  analytics: DerivedAnalytics;
};

export type ExplanationResponse = {
  transaction_id: string;
  anomaly_score: number;
  severity: AnomalyBand;
  top_reasons: string[];
  plain_english_explanation: string;
  signals_observed: Record<string, unknown>;
  severity_rationale: string;
  analyst_notes: string[];
  report_ready_summary: string;
};

export type ReportResponse = {
  title: string;
  report_id: string;
  generated_at: string;
  transaction_snapshot: Record<string, unknown>;
  customer_context: Record<string, unknown>;
  behavioural_signals_observed: string[];
  pattern_interpretation: string;
  analyst_review_summary: string;
  recommended_next_steps: string[];
};

export type CustomerMessageResponse = {
  transaction_id: string;
  sms: string;
  whatsapp: string;
  email: { subject: string; body: string };
};

export type DashboardSummaryResponse = {
  kpis: {
    total_transactions: number;
    high_anomaly_count: number;
    average_amount: number;
    high_velocity_events: number;
  };
  anomaly_trend: Array<{
    date: string;
    transactions: number;
    high_anomaly_transactions: number;
  }>;
  transaction_type_distribution: Array<{ label: string; value: number }>;
  transaction_channel_distribution: Array<{ label: string; value: number }>;
  transaction_hour_distribution: Array<{ hour: number; count: number }>;
  high_activity_customers: Array<{
    customer_id: string;
    transaction_count: number;
    total_amount: number;
  }>;
  recent_suspicious: Array<{
    transaction_id: string;
    customer_id: string | null;
    transaction_amount: number | null;
    transaction_channel: string | null;
    transaction_type: string | null;
    anomaly_score: number;
    anomaly_band: AnomalyBand;
    transaction_timestamp: string | null;
  }>;
};

export type AssistantExplainResponse = {
  transaction_id: string;
  question: string;
  answer: string;
  supporting_signals: string[];
};

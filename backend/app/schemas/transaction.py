from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import PaginatedResponse


class TransactionRecord(BaseModel):
    transaction_id: str
    transaction_timestamp: str | None = None
    transaction_amount: float | None = None
    currency: str | None = None
    transaction_type: str | None = None
    transaction_channel: str | None = None
    customer_id: str | None = None
    account_number: str | None = None
    account_type: str | None = None
    account_open_days: int | None = None
    kyc_level: str | None = None
    customer_home_city: str | None = None
    card_network: str | None = None
    card_present_flag: bool | None = None
    transactions_last_5_minutes: int | None = None
    transactions_last_1_hour: int | None = None
    transactions_last_24_hours: int | None = None
    amount_last_1_hour: float | None = None
    amount_last_24_hours: float | None = None
    avg_transaction_amount_30d: float | None = None
    max_transaction_amount_30d: float | None = None
    unique_beneficiaries_last_24h: int | None = None
    new_beneficiary_added_days: int | None = None
    failed_transactions_last_1h: int | None = None
    login_attempts_last_1h: int | None = None
    transaction_hour: int | None = None
    transaction_day_of_week: str | None = None


class AnomalyFactor(BaseModel):
    factor: str
    detail: str
    impact: int


class DerivedAnalytics(BaseModel):
    anomaly_score: int
    anomaly_band: Literal["low", "medium", "high", "critical"]
    explanation_factors: list[str]
    factors: list[AnomalyFactor]
    report_summary: str
    signals_observed: dict


class TransactionListItem(TransactionRecord):
    anomaly_score: int
    anomaly_band: Literal["low", "medium", "high", "critical"]


class PaginatedTransactionsResponse(PaginatedResponse):
    items: list[TransactionListItem]


class TransactionDetailResponse(BaseModel):
    transaction: TransactionRecord
    analytics: DerivedAnalytics


class ExplanationResponse(BaseModel):
    transaction_id: str
    anomaly_score: int
    severity: Literal["low", "medium", "high", "critical"]
    top_reasons: list[str]
    plain_english_explanation: str
    signals_observed: dict
    severity_rationale: str
    analyst_notes: list[str]
    report_ready_summary: str


class ReportResponse(BaseModel):
    title: str
    report_id: str
    generated_at: str
    transaction_snapshot: dict
    customer_context: dict
    behavioural_signals_observed: list[str]
    pattern_interpretation: str
    analyst_review_summary: str
    recommended_next_steps: list[str]


class CustomerMessageResponse(BaseModel):
    transaction_id: str
    sms: str
    whatsapp: str
    email: dict


class SendCustomerMessageRequest(BaseModel):
    phone_number: str
    channels: list[str] = ["sms", "whatsapp"]


class SendCustomerMessageResponse(BaseModel):
    transaction_id: str
    sms: dict | None = None
    whatsapp: dict | None = None
    timestamp: str


class TransactionSortOptions(BaseModel):
    sort_by: str = "transaction_timestamp"
    sort_order: Literal["asc", "desc"] = "desc"


class TransactionFilterParams(BaseModel):
    search: str | None = None
    transaction_type: str | None = None
    transaction_channel: str | None = None
    min_amount: float | None = Field(default=None, ge=0)
    max_amount: float | None = Field(default=None, ge=0)
    customer_id: str | None = None
    kyc_level: str | None = None
    account_type: str | None = None
    transaction_hour: int | None = Field(default=None, ge=0, le=23)

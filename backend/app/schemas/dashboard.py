from pydantic import BaseModel


class DashboardKPIs(BaseModel):
    total_transactions: int
    high_anomaly_count: int
    average_amount: float
    high_velocity_events: int


class TrendPoint(BaseModel):
    date: str
    transactions: int
    high_anomaly_transactions: int


class DistributionPoint(BaseModel):
    label: str
    value: int


class HourHeatmapPoint(BaseModel):
    hour: int
    count: int


class HighActivityCustomer(BaseModel):
    customer_id: str
    transaction_count: int
    total_amount: float


class SuspiciousTransactionPreview(BaseModel):
    transaction_id: str
    customer_id: str | None = None
    transaction_amount: float | None = None
    transaction_channel: str | None = None
    transaction_type: str | None = None
    anomaly_score: int
    anomaly_band: str
    transaction_timestamp: str | None = None


class PaginatedSuspiciousResponse(BaseModel):
    items: list[SuspiciousTransactionPreview]
    page: int
    page_size: int
    total: int
    total_pages: int


class DashboardSummaryResponse(BaseModel):
    kpis: DashboardKPIs
    anomaly_trend: list[TrendPoint]
    transaction_type_distribution: list[DistributionPoint]
    transaction_channel_distribution: list[DistributionPoint]
    transaction_hour_distribution: list[HourHeatmapPoint]
    high_activity_customers: list[HighActivityCustomer]
    recent_suspicious: PaginatedSuspiciousResponse

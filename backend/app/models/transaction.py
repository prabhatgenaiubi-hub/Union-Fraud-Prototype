from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, Index, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Transaction(Base):
    __tablename__ = "transactions"

    transaction_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    transaction_timestamp: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    transaction_amount: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    currency: Mapped[str | None] = mapped_column(String(12), nullable=True)
    transaction_type: Mapped[str | None] = mapped_column(String(64), nullable=True)
    transaction_channel: Mapped[str | None] = mapped_column(String(64), nullable=True)
    customer_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    account_number: Mapped[str | None] = mapped_column(String(64), nullable=True)
    account_type: Mapped[str | None] = mapped_column(String(64), nullable=True)
    account_open_days: Mapped[int | None] = mapped_column(Integer, nullable=True)
    kyc_level: Mapped[str | None] = mapped_column(String(32), nullable=True)
    customer_home_city: Mapped[str | None] = mapped_column(String(128), nullable=True)
    card_network: Mapped[str | None] = mapped_column(String(32), nullable=True)
    card_present_flag: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    transactions_last_5_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    transactions_last_1_hour: Mapped[int | None] = mapped_column(Integer, nullable=True)
    transactions_last_24_hours: Mapped[int | None] = mapped_column(Integer, nullable=True)
    amount_last_1_hour: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    amount_last_24_hours: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    avg_transaction_amount_30d: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    max_transaction_amount_30d: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    unique_beneficiaries_last_24h: Mapped[int | None] = mapped_column(Integer, nullable=True)
    new_beneficiary_added_days: Mapped[int | None] = mapped_column(Integer, nullable=True)
    failed_transactions_last_1h: Mapped[int | None] = mapped_column(Integer, nullable=True)
    login_attempts_last_1h: Mapped[int | None] = mapped_column(Integer, nullable=True)
    transaction_hour: Mapped[int | None] = mapped_column(Integer, nullable=True)
    transaction_day_of_week: Mapped[str | None] = mapped_column(String(16), nullable=True)


Index("ix_transactions_timestamp", Transaction.transaction_timestamp)
Index("ix_transactions_customer_id", Transaction.customer_id)
Index("ix_transactions_type", Transaction.transaction_type)
Index("ix_transactions_channel", Transaction.transaction_channel)

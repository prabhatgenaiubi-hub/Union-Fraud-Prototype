from datetime import datetime, timezone
from decimal import Decimal

from app.models.transaction import Transaction


def decimal_to_float(value: Decimal | None) -> float | None:
    if value is None:
        return None
    return float(value)


def isoformat_or_none(value: datetime | None) -> str | None:
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.isoformat()


def transaction_to_payload(transaction: Transaction) -> dict:
    return {
        "transaction_id": transaction.transaction_id,
        "transaction_timestamp": isoformat_or_none(transaction.transaction_timestamp),
        "transaction_amount": decimal_to_float(transaction.transaction_amount),
        "currency": transaction.currency,
        "transaction_type": transaction.transaction_type,
        "transaction_channel": transaction.transaction_channel,
        "customer_id": transaction.customer_id,
        "account_number": transaction.account_number,
        "account_type": transaction.account_type,
        "account_open_days": transaction.account_open_days,
        "kyc_level": transaction.kyc_level,
        "customer_home_city": transaction.customer_home_city,
        "card_network": transaction.card_network,
        "card_present_flag": transaction.card_present_flag,
        "transactions_last_5_minutes": transaction.transactions_last_5_minutes,
        "transactions_last_1_hour": transaction.transactions_last_1_hour,
        "transactions_last_24_hours": transaction.transactions_last_24_hours,
        "amount_last_1_hour": decimal_to_float(transaction.amount_last_1_hour),
        "amount_last_24_hours": decimal_to_float(transaction.amount_last_24_hours),
        "avg_transaction_amount_30d": decimal_to_float(transaction.avg_transaction_amount_30d),
        "max_transaction_amount_30d": decimal_to_float(transaction.max_transaction_amount_30d),
        "unique_beneficiaries_last_24h": transaction.unique_beneficiaries_last_24h,
        "new_beneficiary_added_days": transaction.new_beneficiary_added_days,
        "failed_transactions_last_1h": transaction.failed_transactions_last_1h,
        "login_attempts_last_1h": transaction.login_attempts_last_1h,
        "transaction_hour": transaction.transaction_hour,
        "transaction_day_of_week": transaction.transaction_day_of_week,
    }

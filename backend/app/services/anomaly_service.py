from __future__ import annotations

from collections import defaultdict

from app.models.transaction import Transaction
from app.utils.serializers import decimal_to_float


def _safe_float(value: float | int | None) -> float:
    if value is None:
        return 0.0
    return float(value)


def _safe_div(numerator: float, denominator: float) -> float:
    if denominator <= 0:
        return 0.0
    return numerator / denominator


def _normalize_kyc(kyc_level: str | None) -> str:
    if not kyc_level:
        return ""
    return kyc_level.strip().lower()


def evaluate_transaction(transaction: Transaction) -> dict:
    amount = _safe_float(decimal_to_float(transaction.transaction_amount))
    avg_30d = _safe_float(decimal_to_float(transaction.avg_transaction_amount_30d))
    max_30d = _safe_float(decimal_to_float(transaction.max_transaction_amount_30d))
    amount_1h = _safe_float(decimal_to_float(transaction.amount_last_1_hour))
    amount_24h = _safe_float(decimal_to_float(transaction.amount_last_24_hours))

    factors: list[dict] = []
    score = 0

    def add_factor(factor: str, detail: str, impact: int) -> None:
        nonlocal score
        score += impact
        factors.append({"factor": factor, "detail": detail, "impact": impact})

    ratio_avg = _safe_div(amount, avg_30d)
    ratio_max = _safe_div(amount, max_30d)

    if ratio_avg >= 5:
        add_factor(
            "Amount far above 30-day average",
            f"Transaction amount is {ratio_avg:.1f}x of avg_transaction_amount_30d.",
            24,
        )
    elif ratio_avg >= 3:
        add_factor(
            "Amount materially above 30-day average",
            f"Transaction amount is {ratio_avg:.1f}x of avg_transaction_amount_30d.",
            18,
        )
    elif ratio_avg >= 1.8:
        add_factor(
            "Amount elevated vs normal pattern",
            f"Transaction amount is {ratio_avg:.1f}x of avg_transaction_amount_30d.",
            10,
        )

    if max_30d > 0 and ratio_max >= 1:
        add_factor(
            "Amount at or above 30-day historical max",
            "transaction_amount is at/over max_transaction_amount_30d.",
            16,
        )
    elif max_30d > 0 and ratio_max >= 0.9:
        add_factor(
            "Amount close to 30-day historical max",
            "transaction_amount is near max_transaction_amount_30d.",
            10,
        )

    tx_5m = transaction.transactions_last_5_minutes or 0
    tx_1h = transaction.transactions_last_1_hour or 0
    tx_24h = transaction.transactions_last_24_hours or 0

    if tx_5m >= 8:
        add_factor(
            "Very high 5-minute velocity",
            f"transactions_last_5_minutes={tx_5m} indicates intense burst activity.",
            16,
        )
    elif tx_5m >= 4:
        add_factor(
            "Elevated 5-minute velocity",
            f"transactions_last_5_minutes={tx_5m} is above routine pattern.",
            10,
        )

    if tx_1h >= 20:
        add_factor(
            "Very high 1-hour velocity",
            f"transactions_last_1_hour={tx_1h} suggests clustered activity.",
            12,
        )
    elif tx_1h >= 10:
        add_factor(
            "High 1-hour velocity",
            f"transactions_last_1_hour={tx_1h} is elevated.",
            8,
        )

    if tx_24h >= 40:
        add_factor(
            "High 24-hour transaction count",
            f"transactions_last_24_hours={tx_24h} reflects unusual activity density.",
            8,
        )

    if avg_30d > 0 and amount_1h >= avg_30d * 8:
        add_factor(
            "Hourly amount spike",
            "amount_last_1_hour is significantly above 30-day average amount baseline.",
            12,
        )
    elif avg_30d > 0 and amount_1h >= avg_30d * 4:
        add_factor(
            "Hourly amount elevated",
            "amount_last_1_hour is elevated relative to baseline average.",
            7,
        )

    if avg_30d > 0 and amount_24h >= avg_30d * 16:
        add_factor(
            "Daily amount concentration",
            "amount_last_24_hours indicates concentrated spend/load behaviour.",
            7,
        )

    unique_beneficiaries = transaction.unique_beneficiaries_last_24h or 0
    if unique_beneficiaries >= 8:
        add_factor(
            "High beneficiary churn",
            f"unique_beneficiaries_last_24h={unique_beneficiaries} indicates rapid beneficiary spread.",
            11,
        )
    elif unique_beneficiaries >= 4:
        add_factor(
            "Moderate beneficiary churn",
            f"unique_beneficiaries_last_24h={unique_beneficiaries} is above typical levels.",
            6,
        )

    new_beneficiary_days = transaction.new_beneficiary_added_days
    if new_beneficiary_days is not None and new_beneficiary_days <= 1:
        add_factor(
            "Recent beneficiary addition",
            "new_beneficiary_added_days indicates a freshly added beneficiary.",
            9,
        )
    elif new_beneficiary_days is not None and new_beneficiary_days <= 7:
        add_factor(
            "New beneficiary still recent",
            "new_beneficiary_added_days is within the past week.",
            5,
        )

    failed_last_hour = transaction.failed_transactions_last_1h or 0
    login_attempts = transaction.login_attempts_last_1h or 0
    if failed_last_hour >= 4:
        add_factor(
            "Repeated failed transactions",
            f"failed_transactions_last_1h={failed_last_hour} indicates execution friction.",
            10,
        )
    elif failed_last_hour >= 2:
        add_factor(
            "Some failed transaction attempts",
            f"failed_transactions_last_1h={failed_last_hour} is non-trivial.",
            6,
        )

    if login_attempts >= 7:
        add_factor(
            "Elevated login attempts",
            f"login_attempts_last_1h={login_attempts} suggests authentication stress.",
            10,
        )
    elif login_attempts >= 4:
        add_factor(
            "Moderately high login attempts",
            f"login_attempts_last_1h={login_attempts} is above normal.",
            6,
        )

    hour = transaction.transaction_hour
    if hour is not None and hour in {0, 1, 2, 3, 4, 23}:
        add_factor(
            "Off-hour transaction timing",
            f"transaction_hour={hour} falls in lower-activity hours.",
            6,
        )

    account_open_days = transaction.account_open_days or 0
    if account_open_days <= 30 and ratio_avg >= 2:
        add_factor(
            "Young account with elevated amount",
            "account_open_days is low while amount pattern is elevated.",
            8,
        )

    kyc = _normalize_kyc(transaction.kyc_level)
    if kyc in {"min", "minimum", "basic", "low", "tier1", "tier-1"} and (tx_5m >= 4 or ratio_avg >= 2):
        add_factor(
            "KYC sensitivity under intense behaviour",
            "kyc_level suggests tighter review for current velocity/amount pattern.",
            7,
        )

    channel = (transaction.transaction_channel or "").strip().lower()
    if transaction.card_present_flag is False and channel in {"pos", "atm"}:
        add_factor(
            "Card presence/channel inconsistency",
            "card_present_flag is false for a typically card-present channel.",
            7,
        )

    score = max(0, min(100, score))

    if score >= 85:
        band = "critical"
    elif score >= 65:
        band = "high"
    elif score >= 35:
        band = "medium"
    else:
        band = "low"

    sorted_factors = sorted(factors, key=lambda item: item["impact"], reverse=True)
    explanation_factors = [f"{item['factor']}: {item['detail']}" for item in sorted_factors[:5]]

    if sorted_factors:
        focus = "; ".join(item["factor"] for item in sorted_factors[:3])
        report_summary = (
            f"{band.title()} anomaly profile. Primary drivers: {focus}. "
            "Use this as an investigation aid rather than a final fraud decision."
        )
    else:
        report_summary = "Low anomaly profile with no strong risk spikes from available behavioural fields."

    signals_observed = defaultdict(lambda: None)
    signals_observed.update(
        {
            "transaction_amount": amount,
            "avg_transaction_amount_30d": avg_30d,
            "max_transaction_amount_30d": max_30d,
            "transactions_last_5_minutes": tx_5m,
            "transactions_last_1_hour": tx_1h,
            "transactions_last_24_hours": tx_24h,
            "amount_last_1_hour": amount_1h,
            "amount_last_24_hours": amount_24h,
            "unique_beneficiaries_last_24h": unique_beneficiaries,
            "new_beneficiary_added_days": new_beneficiary_days,
            "failed_transactions_last_1h": failed_last_hour,
            "login_attempts_last_1h": login_attempts,
            "transaction_hour": hour,
            "account_open_days": account_open_days,
            "kyc_level": transaction.kyc_level,
            "transaction_channel": transaction.transaction_channel,
            "card_present_flag": transaction.card_present_flag,
        }
    )

    return {
        "anomaly_score": score,
        "anomaly_band": band,
        "explanation_factors": explanation_factors,
        "factors": sorted_factors,
        "signals_observed": dict(signals_observed),
        "report_summary": report_summary,
    }

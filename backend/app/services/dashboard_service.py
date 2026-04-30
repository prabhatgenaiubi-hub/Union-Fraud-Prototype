from collections import defaultdict

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.services.anomaly_service import evaluate_transaction
from app.utils.serializers import decimal_to_float, isoformat_or_none


def _get_all_suspicious_transactions(db: Session) -> list[dict]:
    """Get all suspicious transactions (score >= 65)"""
    transactions = db.scalars(select(Transaction)).all()
    recent_suspicious: list[dict] = []
    
    for transaction in transactions:
        analysis = evaluate_transaction(transaction)
        score = analysis["anomaly_score"]
        band = analysis["anomaly_band"]
        
        if score >= 65:
            recent_suspicious.append({
                "transaction_id": transaction.transaction_id,
                "customer_id": transaction.customer_id,
                "transaction_amount": decimal_to_float(transaction.transaction_amount),
                "transaction_channel": transaction.transaction_channel,
                "transaction_type": transaction.transaction_type,
                "anomaly_score": score,
                "anomaly_band": band,
                "transaction_timestamp": isoformat_or_none(transaction.transaction_timestamp),
            })
    
    recent_suspicious.sort(key=lambda item: item["transaction_timestamp"] or "", reverse=True)
    return recent_suspicious


def get_dashboard_summary(db: Session, page: int = 1, page_size: int = 20) -> dict:
    total_transactions = db.scalar(select(func.count(Transaction.transaction_id))) or 0
    average_amount_raw = db.scalar(select(func.avg(Transaction.transaction_amount)))
    average_amount = float(average_amount_raw or 0)

    transactions = db.scalars(select(Transaction)).all()

    high_anomaly_count = 0
    high_velocity_events = 0
    type_distribution: dict[str, int] = defaultdict(int)
    channel_distribution: dict[str, int] = defaultdict(int)
    hour_distribution: dict[int, int] = defaultdict(int)
    trend: dict[str, dict[str, int]] = defaultdict(lambda: {"transactions": 0, "high_anomaly_transactions": 0})
    customer_rollup: dict[str, dict[str, float]] = defaultdict(lambda: {"count": 0, "amount": 0.0})

    recent_suspicious = _get_all_suspicious_transactions(db)

    for transaction in transactions:
        analysis = evaluate_transaction(transaction)
        score = analysis["anomaly_score"]

        if score >= 65:
            high_anomaly_count += 1

        if (transaction.transactions_last_5_minutes or 0) >= 4 or (transaction.transactions_last_1_hour or 0) >= 10:
            high_velocity_events += 1

        type_distribution[transaction.transaction_type or "Unknown"] += 1
        channel_distribution[transaction.transaction_channel or "Unknown"] += 1

        hour = transaction.transaction_hour
        if hour is not None:
            hour_distribution[hour] += 1

        if transaction.transaction_timestamp is not None:
            day_key = transaction.transaction_timestamp.date().isoformat()
        else:
            day_key = "Unknown"
        trend[day_key]["transactions"] += 1
        if score >= 65:
            trend[day_key]["high_anomaly_transactions"] += 1

        customer_id = transaction.customer_id or "Unknown"
        customer_rollup[customer_id]["count"] += 1
        customer_rollup[customer_id]["amount"] += decimal_to_float(transaction.transaction_amount) or 0.0

    trend_points = [
        {
            "date": date,
            "transactions": values["transactions"],
            "high_anomaly_transactions": values["high_anomaly_transactions"],
        }
        for date, values in trend.items()
    ]
    trend_points.sort(key=lambda item: item["date"])

    high_activity_customers = [
        {
            "customer_id": customer_id,
            "transaction_count": int(values["count"]),
            "total_amount": round(values["amount"], 2),
        }
        for customer_id, values in customer_rollup.items()
    ]
    high_activity_customers.sort(key=lambda item: (item["transaction_count"], item["total_amount"]), reverse=True)

    # Paginate suspicious transactions (limit to 100 total)
    recent_suspicious = recent_suspicious[:100]
    total_suspicious = len(recent_suspicious)
    page = max(page, 1)
    page_size = min(max(page_size, 1), 100)
    offset = (page - 1) * page_size
    total_pages = (total_suspicious + page_size - 1) // page_size if total_suspicious > 0 else 0
    paginated_suspicious = recent_suspicious[offset : offset + page_size]

    return {
        "kpis": {
            "total_transactions": int(total_transactions),
            "high_anomaly_count": int(high_anomaly_count),
            "average_amount": round(average_amount, 2),
            "high_velocity_events": int(high_velocity_events),
        },
        "anomaly_trend": trend_points[-30:],
        "transaction_type_distribution": [
            {"label": label, "value": value}
            for label, value in sorted(type_distribution.items(), key=lambda item: item[1], reverse=True)
        ],
        "transaction_channel_distribution": [
            {"label": label, "value": value}
            for label, value in sorted(channel_distribution.items(), key=lambda item: item[1], reverse=True)
        ],
        "transaction_hour_distribution": [
            {"hour": hour, "count": count}
            for hour, count in sorted(hour_distribution.items(), key=lambda item: item[0])
        ],
        "high_activity_customers": high_activity_customers[:8],
        "recent_suspicious": {
            "items": paginated_suspicious,
            "page": page,
            "page_size": page_size,
            "total": total_suspicious,
            "total_pages": total_pages,
        },
    }

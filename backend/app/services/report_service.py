from datetime import datetime, timezone

from app.models.transaction import Transaction
from app.services.anomaly_service import evaluate_transaction
from app.services.explanation_service import generate_explanation
from app.utils.serializers import transaction_to_payload


def generate_investigation_report(transaction: Transaction) -> dict:
    analysis = evaluate_transaction(transaction)
    explanation = generate_explanation(transaction)

    generated_at = datetime.now(timezone.utc).isoformat()
    report_id = f"RPT-{transaction.transaction_id}-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"

    behavioural_signals = [
        f"{factor['factor']}: {factor['detail']}" for factor in analysis["factors"]
    ] or ["No major behavioural anomaly spikes were detected."]

    customer_context = {
        "customer_id": transaction.customer_id,
        "account_number": transaction.account_number,
        "account_type": transaction.account_type,
        "account_open_days": transaction.account_open_days,
        "kyc_level": transaction.kyc_level,
        "customer_home_city": transaction.customer_home_city,
    }

    recommended_steps = [
        "Perform maker-checker review of transaction metadata and linked account activity.",
        "Initiate customer verification using neutral confirmation messaging.",
        "Monitor subsequent transactions for continued velocity or beneficiary churn behaviour.",
    ]
    if analysis["anomaly_band"] in {"high", "critical"}:
        recommended_steps.insert(0, "Temporarily increase monitoring priority for this customer/account cluster.")

    return {
        "title": f"Fraud Investigation Aid - Transaction {transaction.transaction_id}",
        "report_id": report_id,
        "generated_at": generated_at,
        "transaction_snapshot": transaction_to_payload(transaction),
        "customer_context": customer_context,
        "behavioural_signals_observed": behavioural_signals,
        "pattern_interpretation": explanation["plain_english_explanation"],
        "analyst_review_summary": explanation["report_ready_summary"],
        "recommended_next_steps": recommended_steps,
    }

from app.models.transaction import Transaction
from app.services.anomaly_service import evaluate_transaction


def generate_explanation(transaction: Transaction) -> dict:
    analysis = evaluate_transaction(transaction)
    top = analysis["factors"][:3]

    top_reasons = [f"{item['factor']} ({item['impact']} pts)" for item in top] or [
        "No significant anomaly trigger from current behaviour profile."
    ]

    if analysis["anomaly_band"] in {"high", "critical"}:
        rationale = (
            "Severity is elevated because multiple high-impact behavioural and velocity indicators "
            "appear together in the same transaction context."
        )
    elif analysis["anomaly_band"] == "medium":
        rationale = (
            "Severity is medium due to a limited but meaningful set of unusual signals requiring analyst review."
        )
    else:
        rationale = "Severity is low because observed values remain close to typical behavioural ranges."

    plain_english = (
        f"Transaction {transaction.transaction_id} has an anomaly score of {analysis['anomaly_score']} "
        f"({analysis['anomaly_band']}). "
        f"Primary indicators are: {', '.join(item['factor'] for item in top) if top else 'no dominant signals'}"
        "."
    )

    analyst_notes = [
        "Validate customer intent through neutral verification before action.",
        "Review linked activity for the same customer_id and account_number around transaction_timestamp.",
    ]

    if (transaction.failed_transactions_last_1h or 0) > 0 or (transaction.login_attempts_last_1h or 0) > 0:
        analyst_notes.append("Inspect authentication and failed-attempt telemetry for takeover indicators.")
    if (transaction.new_beneficiary_added_days or 9999) <= 7:
        analyst_notes.append("Verify beneficiary legitimacy due to recency of beneficiary addition.")

    return {
        "transaction_id": transaction.transaction_id,
        "anomaly_score": analysis["anomaly_score"],
        "severity": analysis["anomaly_band"],
        "top_reasons": top_reasons,
        "plain_english_explanation": plain_english,
        "signals_observed": analysis["signals_observed"],
        "severity_rationale": rationale,
        "analyst_notes": analyst_notes,
        "report_ready_summary": analysis["report_summary"],
    }

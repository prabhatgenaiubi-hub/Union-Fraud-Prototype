from datetime import timezone

from app.models.transaction import Transaction


def generate_customer_messages(transaction: Transaction) -> dict:
    timestamp = transaction.transaction_timestamp
    ts_text = (
        timestamp.astimezone(timezone.utc).strftime("%d %b %Y %H:%M UTC")
        if timestamp is not None
        else "recently"
    )
    amount = float(transaction.transaction_amount) if transaction.transaction_amount is not None else None
    currency = transaction.currency or "INR"
    amount_text = f"{currency} {amount:,.2f}" if amount is not None else "a recent"

    txn_context = (
        f"{amount_text} {transaction.transaction_type or 'transaction'} via "
        f"{transaction.transaction_channel or 'digital channel'} at {ts_text}"
    )

    sms = (
        "Union Bank: We noticed unusual activity on your account "
        f"({txn_context}). If this was you, no action needed. If not, contact us immediately."
    )

    whatsapp = (
        "Hello from Union Bank of India. We observed an unusual activity pattern linked to your account "
        f"for {txn_context}. Please confirm if this was initiated by you. "
        "If not, reply NO and contact official support promptly."
    )

    email_subject = "Union Bank Transaction Verification Request"
    email_body = (
        "Dear Customer,\n\n"
        "For your account safety, we are verifying a transaction pattern that appears unusual compared to your recent activity.\n"
        f"Reference context: {txn_context}.\n\n"
        "If this transaction was authorized by you, no further action is required. "
        "If not, please contact Union Bank support using official channels immediately.\n\n"
        "Regards,\nUnion Bank Fraud Prevention Team"
    )

    return {
        "transaction_id": transaction.transaction_id,
        "sms": sms,
        "whatsapp": whatsapp,
        "email": {"subject": email_subject, "body": email_body},
    }

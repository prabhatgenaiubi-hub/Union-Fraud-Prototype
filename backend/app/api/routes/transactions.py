from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.orm import Session
from datetime import datetime

from app.db.session import get_db
from app.models.generated_message import GeneratedMessage
from app.models.generated_report import GeneratedReport
from app.models.transaction import Transaction
from app.schemas.transaction import (
    CustomerMessageResponse,
    ExplanationResponse,
    PaginatedTransactionsResponse,
    ReportResponse,
    SendCustomerMessageRequest,
    SendCustomerMessageResponse,
    TransactionDetailResponse,
)
from app.services.anomaly_service import evaluate_transaction
from app.services.explanation_service import generate_explanation
from app.services.message_service import generate_customer_messages
from app.services.report_service import generate_investigation_report
from app.services.twilio_service import send_customer_verification_sms, send_customer_verification_whatsapp
from app.utils.serializers import transaction_to_payload


router = APIRouter(prefix="/transactions", tags=["transactions"])


SORTABLE_COLUMNS = {
    "transaction_id": Transaction.transaction_id,
    "transaction_timestamp": Transaction.transaction_timestamp,
    "transaction_amount": Transaction.transaction_amount,
    "transaction_type": Transaction.transaction_type,
    "transaction_channel": Transaction.transaction_channel,
    "customer_id": Transaction.customer_id,
    "kyc_level": Transaction.kyc_level,
    "account_type": Transaction.account_type,
    "transaction_hour": Transaction.transaction_hour,
}


def _get_transaction_or_404(db: Session, transaction_id: str) -> Transaction:
    transaction = db.get(Transaction, transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return transaction


@router.get("", response_model=PaginatedTransactionsResponse)
def list_transactions(
    page: int = 1,
    page_size: int = 25,
    search: str | None = None,
    transaction_type: str | None = None,
    transaction_channel: str | None = None,
    min_amount: float | None = None,
    max_amount: float | None = None,
    customer_id: str | None = None,
    kyc_level: str | None = None,
    account_type: str | None = None,
    transaction_hour: int | None = None,
    sort_by: str = "transaction_timestamp",
    sort_order: str = "desc",
    db: Session = Depends(get_db),
) -> PaginatedTransactionsResponse:
    page = max(page, 1)
    page_size = min(max(page_size, 1), 100)

    query = select(Transaction)

    if search:
        pattern = f"%{search}%"
        query = query.where(
            or_(
                Transaction.transaction_id.ilike(pattern),
                Transaction.customer_id.ilike(pattern),
                Transaction.account_number.ilike(pattern),
            )
        )
    if transaction_type:
        query = query.where(Transaction.transaction_type == transaction_type)
    if transaction_channel:
        query = query.where(Transaction.transaction_channel == transaction_channel)
    if min_amount is not None:
        query = query.where(Transaction.transaction_amount >= min_amount)
    if max_amount is not None:
        query = query.where(Transaction.transaction_amount <= max_amount)
    if customer_id:
        query = query.where(Transaction.customer_id == customer_id)
    if kyc_level:
        query = query.where(Transaction.kyc_level == kyc_level)
    if account_type:
        query = query.where(Transaction.account_type == account_type)
    if transaction_hour is not None:
        query = query.where(Transaction.transaction_hour == transaction_hour)

    sort_order_normalized = "desc" if sort_order.lower() == "desc" else "asc"

    if sort_by == "anomaly_score":
        scoped_transactions = db.scalars(query).all()
        scored_items = []
        for transaction in scoped_transactions:
            analytics = evaluate_transaction(transaction)
            item = transaction_to_payload(transaction)
            item["anomaly_score"] = analytics["anomaly_score"]
            item["anomaly_band"] = analytics["anomaly_band"]
            scored_items.append(item)

        scored_items.sort(
            key=lambda entry: entry["anomaly_score"],
            reverse=sort_order_normalized == "desc",
        )
        total = len(scored_items)
        offset = (page - 1) * page_size
        items = scored_items[offset : offset + page_size]
    else:
        count_query = select(func.count()).select_from(query.subquery())
        total = db.scalar(count_query) or 0

        sort_column = SORTABLE_COLUMNS.get(sort_by, Transaction.transaction_timestamp)
        ordering = desc(sort_column) if sort_order_normalized == "desc" else asc(sort_column)
        query = query.order_by(ordering)

        offset = (page - 1) * page_size
        transactions = db.scalars(query.offset(offset).limit(page_size)).all()

        items = []
        for transaction in transactions:
            analytics = evaluate_transaction(transaction)
            item = transaction_to_payload(transaction)
            item["anomaly_score"] = analytics["anomaly_score"]
            item["anomaly_band"] = analytics["anomaly_band"]
            items.append(item)

    total_pages = (total + page_size - 1) // page_size if total else 0

    return PaginatedTransactionsResponse(
        items=items,
        page=page,
        page_size=page_size,
        total=total,
        total_pages=total_pages,
    )


@router.get("/{transaction_id}", response_model=TransactionDetailResponse)
def get_transaction(transaction_id: str, db: Session = Depends(get_db)) -> TransactionDetailResponse:
    transaction = _get_transaction_or_404(db, transaction_id)
    analytics = evaluate_transaction(transaction)
    return TransactionDetailResponse(
        transaction=transaction_to_payload(transaction),
        analytics=analytics,
    )


@router.get("/{transaction_id}/explanation", response_model=ExplanationResponse)
def get_transaction_explanation(transaction_id: str, db: Session = Depends(get_db)) -> ExplanationResponse:
    transaction = _get_transaction_or_404(db, transaction_id)
    explanation = generate_explanation(transaction)
    return ExplanationResponse(**explanation)


@router.get("/{transaction_id}/report", response_model=ReportResponse)
def get_transaction_report(transaction_id: str, db: Session = Depends(get_db)) -> ReportResponse:
    transaction = _get_transaction_or_404(db, transaction_id)
    report = generate_investigation_report(transaction)

    db.add(GeneratedReport(transaction_id=transaction.transaction_id, report_payload=report))
    db.commit()

    return ReportResponse(**report)


@router.get("/{transaction_id}/customer-message", response_model=CustomerMessageResponse)
def get_customer_message(transaction_id: str, db: Session = Depends(get_db)) -> CustomerMessageResponse:
    transaction = _get_transaction_or_404(db, transaction_id)
    messages = generate_customer_messages(transaction)

    db.add(GeneratedMessage(transaction_id=transaction.transaction_id, message_payload=messages))
    db.commit()

    return CustomerMessageResponse(**messages)


@router.post("/{transaction_id}/send-verification", response_model=SendCustomerMessageResponse)
def send_verification_message(
    transaction_id: str,
    request: SendCustomerMessageRequest,
    db: Session = Depends(get_db),
) -> SendCustomerMessageResponse:
    """Send SMS and/or WhatsApp verification message to customer"""
    transaction = _get_transaction_or_404(db, transaction_id)
    messages = generate_customer_messages(transaction)
    
    result = {
        "transaction_id": transaction_id,
        "timestamp": datetime.utcnow().isoformat(),
    }
    
    if "sms" in request.channels:
        sms_response = send_customer_verification_sms(request.phone_number, messages["sms"])
        result["sms"] = sms_response
    
    if "whatsapp" in request.channels:
        whatsapp_response = send_customer_verification_whatsapp(request.phone_number, messages["whatsapp"])
        result["whatsapp"] = whatsapp_response
    
    return SendCustomerMessageResponse(**result)

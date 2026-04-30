from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.analyst_query import AnalystQuery
from app.models.transaction import Transaction
from app.schemas.assistant import AssistantExplainRequest, AssistantExplainResponse
from app.services.assistant_service import answer_question


router = APIRouter(prefix="/assistant", tags=["assistant"])


@router.post("/explain", response_model=AssistantExplainResponse)
def explain_with_assistant(payload: AssistantExplainRequest, db: Session = Depends(get_db)) -> AssistantExplainResponse:
    transaction = db.get(Transaction, payload.transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")

    response = answer_question(transaction, payload.question)

    db.add(
        AnalystQuery(
            transaction_id=payload.transaction_id,
            question=payload.question,
            response=response["answer"],
        )
    )
    db.commit()

    return AssistantExplainResponse(**response)

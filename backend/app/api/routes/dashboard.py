from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.dashboard import DashboardSummaryResponse
from app.services.dashboard_service import get_dashboard_summary


router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummaryResponse)
def dashboard_summary(page: int = 1, page_size: int = 20, db: Session = Depends(get_db)) -> DashboardSummaryResponse:
    summary = get_dashboard_summary(db, page=page, page_size=page_size)
    return DashboardSummaryResponse(**summary)

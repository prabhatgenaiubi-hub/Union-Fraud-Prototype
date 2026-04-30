from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.imports import ImportResponse
from app.services.import_service import import_excel_bytes


router = APIRouter(prefix="/import", tags=["import"])


@router.post("/excel", response_model=ImportResponse)
async def import_excel(file: UploadFile = File(...), db: Session = Depends(get_db)) -> ImportResponse:
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is required")
    if not file.filename.lower().endswith((".xlsx", ".xls")):
        raise HTTPException(status_code=400, detail="Only Excel files are supported")

    content = await file.read()
    try:
        result = import_excel_bytes(db, content=content, filename=file.filename)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover - endpoint-level fallback
        raise HTTPException(status_code=500, detail=f"Failed to import file: {exc}") from exc
    return ImportResponse(**result)

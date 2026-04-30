from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from io import BytesIO
from pathlib import Path
from typing import Any

import pandas as pd
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.models.import_job import ImportJob
from app.models.transaction import Transaction


REQUIRED_COLUMNS = [
    "transaction_id",
    "transaction_timestamp",
    "transaction_amount",
    "currency",
    "transaction_type",
    "transaction_channel",
    "customer_id",
    "account_number",
    "account_type",
    "account_open_days",
    "kyc_level",
    "customer_home_city",
    "card_network",
    "card_present_flag",
    "transactions_last_5_minutes",
    "transactions_last_1_hour",
    "transactions_last_24_hours",
    "amount_last_1_hour",
    "amount_last_24_hours",
    "avg_transaction_amount_30d",
    "max_transaction_amount_30d",
    "unique_beneficiaries_last_24h",
    "new_beneficiary_added_days",
    "failed_transactions_last_1h",
    "login_attempts_last_1h",
    "transaction_hour",
    "transaction_day_of_week",
]


def _normalize_bool(value: Any) -> bool | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if text in {"1", "true", "t", "yes", "y"}:
        return True
    if text in {"0", "false", "f", "no", "n"}:
        return False
    return None


def _to_int(value: Any) -> int | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return None


def _to_decimal(value: Any) -> Decimal | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    try:
        return Decimal(str(value)).quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError):
        return None


def _to_datetime(value: Any) -> datetime | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    parsed = pd.to_datetime(value, errors="coerce", utc=True)
    if pd.isna(parsed):
        return None
    return parsed.to_pydatetime().astimezone(timezone.utc)


def _to_text(value: Any) -> str | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    normalized = str(value).strip()
    return normalized or None


def _parse_row(row: dict) -> dict:
    return {
        "transaction_id": _to_text(row.get("transaction_id")) or "",
        "transaction_timestamp": _to_datetime(row.get("transaction_timestamp")),
        "transaction_amount": _to_decimal(row.get("transaction_amount")),
        "currency": _to_text(row.get("currency")),
        "transaction_type": _to_text(row.get("transaction_type")),
        "transaction_channel": _to_text(row.get("transaction_channel")),
        "customer_id": _to_text(row.get("customer_id")),
        "account_number": _to_text(row.get("account_number")),
        "account_type": _to_text(row.get("account_type")),
        "account_open_days": _to_int(row.get("account_open_days")),
        "kyc_level": _to_text(row.get("kyc_level")),
        "customer_home_city": _to_text(row.get("customer_home_city")),
        "card_network": _to_text(row.get("card_network")),
        "card_present_flag": _normalize_bool(row.get("card_present_flag")),
        "transactions_last_5_minutes": _to_int(row.get("transactions_last_5_minutes")),
        "transactions_last_1_hour": _to_int(row.get("transactions_last_1_hour")),
        "transactions_last_24_hours": _to_int(row.get("transactions_last_24_hours")),
        "amount_last_1_hour": _to_decimal(row.get("amount_last_1_hour")),
        "amount_last_24_hours": _to_decimal(row.get("amount_last_24_hours")),
        "avg_transaction_amount_30d": _to_decimal(row.get("avg_transaction_amount_30d")),
        "max_transaction_amount_30d": _to_decimal(row.get("max_transaction_amount_30d")),
        "unique_beneficiaries_last_24h": _to_int(row.get("unique_beneficiaries_last_24h")),
        "new_beneficiary_added_days": _to_int(row.get("new_beneficiary_added_days")),
        "failed_transactions_last_1h": _to_int(row.get("failed_transactions_last_1h")),
        "login_attempts_last_1h": _to_int(row.get("login_attempts_last_1h")),
        "transaction_hour": _to_int(row.get("transaction_hour")),
        "transaction_day_of_week": _to_text(row.get("transaction_day_of_week")),
    }


def _read_excel(content: bytes) -> pd.DataFrame:
    return pd.read_excel(BytesIO(content))


def _validate_columns(df: pd.DataFrame) -> None:
    columns = [str(col).strip() for col in df.columns]
    df.columns = columns
    missing = [col for col in REQUIRED_COLUMNS if col not in columns]
    if missing:
        missing_text = ", ".join(missing)
        raise ValueError(f"Missing required columns: {missing_text}")


def _persist_records(db: Session, records: list[dict]) -> int:
    valid_records = [record for record in records if record["transaction_id"]]
    if not valid_records:
        return 0

    ids = [record["transaction_id"] for record in valid_records]
    db.execute(delete(Transaction).where(Transaction.transaction_id.in_(ids)))
    db.bulk_insert_mappings(Transaction, valid_records)
    return len(valid_records)


def import_excel_bytes(db: Session, *, content: bytes, filename: str) -> dict:
    job = ImportJob(filename=filename, status="running")
    db.add(job)
    db.commit()
    db.refresh(job)

    try:
        df = _read_excel(content)
        _validate_columns(df)
        df = df[REQUIRED_COLUMNS]

        records = [_parse_row(row) for row in df.to_dict(orient="records")]
        imported_rows = _persist_records(db, records)

        job.status = "completed"
        job.total_rows = len(records)
        job.imported_rows = imported_rows
        job.completed_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(job)
    except Exception as exc:  # pragma: no cover - defensive handling for import endpoint
        db.rollback()
        job.status = "failed"
        job.error_message = str(exc)
        job.completed_at = datetime.now(timezone.utc)
        db.add(job)
        db.commit()
        db.refresh(job)
        raise

    return {
        "import_job_id": job.id,
        "filename": job.filename,
        "total_rows": job.total_rows,
        "imported_rows": job.imported_rows,
        "status": job.status,
    }


def import_excel_path(db: Session, *, path: str) -> dict:
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"Excel file not found: {path}")
    content = file_path.read_bytes()
    return import_excel_bytes(db, content=content, filename=file_path.name)

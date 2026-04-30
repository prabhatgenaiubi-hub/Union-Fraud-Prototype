import argparse

from app.db.init_db import create_tables
from app.db.session import SessionLocal
from app.services.import_service import import_excel_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Import fraud monitoring Excel data into PostgreSQL")
    parser.add_argument("--path", required=True, help="Path to Excel file")
    args = parser.parse_args()

    create_tables()

    db = SessionLocal()
    try:
        result = import_excel_path(db, path=args.path)
    finally:
        db.close()

    print(
        f"Import complete | job={result['import_job_id']} "
        f"rows={result['imported_rows']}/{result['total_rows']} status={result['status']}"
    )


if __name__ == "__main__":
    main()

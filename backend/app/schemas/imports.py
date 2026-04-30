from pydantic import BaseModel


class ImportResponse(BaseModel):
    import_job_id: str
    filename: str
    total_rows: int
    imported_rows: int
    status: str

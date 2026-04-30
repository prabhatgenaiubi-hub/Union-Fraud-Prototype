from app.db.base import Base
from app.db.session import engine
from app.models import (  # noqa: F401
    AnalystQuery,
    GeneratedMessage,
    GeneratedReport,
    ImportJob,
    Transaction,
)


def create_tables() -> None:
    Base.metadata.create_all(bind=engine)

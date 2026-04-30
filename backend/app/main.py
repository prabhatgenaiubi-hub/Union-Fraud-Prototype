from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import assistant, dashboard, health, imports, transactions
from app.core.config import settings
from app.db.init_db import create_tables


app = FastAPI(title=settings.project_name, version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.frontend_origin.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    create_tables()


app.include_router(health.router, prefix=settings.api_v1_str)
app.include_router(imports.router, prefix=settings.api_v1_str)
app.include_router(transactions.router, prefix=settings.api_v1_str)
app.include_router(dashboard.router, prefix=settings.api_v1_str)
app.include_router(assistant.router, prefix=settings.api_v1_str)

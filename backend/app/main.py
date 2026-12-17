from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.database import Base, engine
import app.models  # noqa: F401 - register metadata

app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    description="ChabiLelo (Goodlad Twinstars) — Centralized Holiday Membership Exchange Platform",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    # Phase 1 convenience for local SQLite; use Alembic migrations for Postgres in Phase 2+
    if settings.DATABASE_URL.startswith("sqlite"):
        Base.metadata.create_all(bind=engine)


@app.get("/health", tags=["System"])
def health_check() -> dict[str, str]:
    return {"status": "ok", "product": "ChabiLelo", "brand": "Goodlad Twinstars"}


app.include_router(api_router, prefix="/api/v1")

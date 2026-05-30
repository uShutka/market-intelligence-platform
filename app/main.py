from contextlib import asynccontextmanager

from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator

from app.api.routes import router
from app.core.config import get_settings
from app.db.models import Base
from app.db.seed import seed_default_sources
from app.db.session import SessionLocal, engine
from app.services.scheduler import create_collection_scheduler

settings = get_settings()
scheduler = None


@asynccontextmanager
async def lifespan(_: FastAPI):
    global scheduler

    if settings.auto_create_tables:
        Base.metadata.create_all(bind=engine)
        db = SessionLocal()
        try:
            seed_default_sources(db)
        finally:
            db.close()

    if settings.scheduler_enabled and scheduler is None:
        scheduler = create_collection_scheduler(SessionLocal, settings)
        scheduler.start()

    try:
        yield
    finally:
        if scheduler is not None:
            scheduler.shutdown(wait=False)
            scheduler = None


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Market Intelligence & Competitor Analytics Platform API",
    lifespan=lifespan,
)
app.include_router(router)
Instrumentator().instrument(app).expose(app, include_in_schema=False)

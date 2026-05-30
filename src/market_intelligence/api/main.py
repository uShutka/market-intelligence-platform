from contextlib import asynccontextmanager

from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator

from market_intelligence.api.routes.endpoints import router
from market_intelligence.config import get_settings
from market_intelligence.database.models import Base
from market_intelligence.database.seed import seed_default_sources
from market_intelligence.database.session import SessionLocal, engine
from market_intelligence.logging_config import configure_logging
from market_intelligence.services.scheduler import create_collection_scheduler

settings = get_settings()
scheduler = None
configure_logging(settings.environment)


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

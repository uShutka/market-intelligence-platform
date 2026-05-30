from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import sessionmaker

from market_intelligence.config import Settings
from market_intelligence.services.price_service import CollectionService


def create_collection_scheduler(
    session_factory: sessionmaker,
    settings: Settings,
) -> BackgroundScheduler:
    scheduler = BackgroundScheduler(timezone="UTC")

    def collect_all_sources() -> None:
        db = session_factory()
        try:
            CollectionService(db, settings=settings).run()
        finally:
            db.close()

    scheduler.add_job(
        collect_all_sources,
        trigger="interval",
        minutes=settings.collection_interval_minutes,
        id="collect_all_sources",
        replace_existing=True,
        max_instances=1,
    )
    return scheduler

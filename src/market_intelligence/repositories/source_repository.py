from sqlalchemy import select
from sqlalchemy.orm import Session

from market_intelligence.database.models import Source


class SourceRepository:
    def __init__(self, db: Session):
        self.db = db

    def active_sources(self, source_id: int | None = None) -> list[Source]:
        query = select(Source).where(Source.is_active.is_(True))
        if source_id is not None:
            query = query.where(Source.id == source_id)
        return list(self.db.scalars(query.order_by(Source.name)).all())

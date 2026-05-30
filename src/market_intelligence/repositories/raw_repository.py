from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from market_intelligence.database.models import RawProductSnapshot
from market_intelligence.schemas import ProductSnapshot


class RawSnapshotRepository:
    def __init__(self, db: Session):
        self.db = db

    def record(
        self,
        source_id: int,
        snapshot: ProductSnapshot,
        validation_status: str = "valid",
        validation_errors: str | None = None,
    ) -> RawProductSnapshot:
        raw_snapshot = RawProductSnapshot(
            source_id=source_id,
            external_id=snapshot.external_id,
            payload=snapshot.model_dump(mode="json"),
            validation_status=validation_status,
            validation_errors=validation_errors,
            collected_at=snapshot.collected_at or datetime.now(timezone.utc),
        )
        self.db.add(raw_snapshot)
        return raw_snapshot

    def latest(self, limit: int = 100) -> list[RawProductSnapshot]:
        return list(
            self.db.scalars(
                select(RawProductSnapshot)
                .order_by(RawProductSnapshot.collected_at.desc(), RawProductSnapshot.id.desc())
                .limit(limit)
            ).all()
        )

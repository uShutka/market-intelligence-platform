from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from market_intelligence.database.models import PriceAlert, PriceHistory, Product
from market_intelligence.schemas import ProductSnapshot


class PriceRepository:
    def __init__(self, db: Session):
        self.db = db

    def latest_history(self, product_id: int) -> PriceHistory | None:
        return self.db.scalar(
            select(PriceHistory)
            .where(PriceHistory.product_id == product_id)
            .order_by(PriceHistory.collected_at.desc(), PriceHistory.id.desc())
            .limit(1)
        )

    def add_history(self, product: Product, snapshot: ProductSnapshot) -> PriceHistory:
        history = PriceHistory(
            product_id=product.id,
            price=snapshot.price,
            currency=snapshot.currency,
            availability=snapshot.availability,
            collected_at=snapshot.collected_at or datetime.now(timezone.utc),
        )
        self.db.add(history)
        return history

    def add_alerts(self, alerts: list[PriceAlert]) -> None:
        self.db.add_all(alerts)

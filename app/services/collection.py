from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.collectors.registry import build_collector
from app.core.config import Settings, get_settings
from app.db.models import CollectionRun, PriceAlert, PriceHistory, Product, Source
from app.schemas import ProductSnapshot
from app.services.normalization import normalize_product_name
from app.services.telegram import TelegramNotifier


class CollectionService:
    def __init__(
        self,
        db: Session,
        settings: Settings | None = None,
        notifier: TelegramNotifier | None = None,
    ):
        self.db = db
        self.settings = settings or get_settings()
        self.notifier = notifier or TelegramNotifier(self.settings)

    def run(self, source_id: int | None = None) -> list[CollectionRun]:
        query = select(Source).where(Source.is_active.is_(True))
        if source_id is not None:
            query = query.where(Source.id == source_id)

        sources = self.db.scalars(query.order_by(Source.name)).all()
        if source_id is not None and not sources:
            raise ValueError(f"Active source does not exist: {source_id}")

        return [self._run_source(source) for source in sources]

    def _run_source(self, source: Source) -> CollectionRun:
        run = CollectionRun(source_id=source.id, status="running")
        self.db.add(run)
        self.db.commit()
        self.db.refresh(run)

        alerts: list[PriceAlert] = []
        try:
            collector = build_collector(source)
            snapshots = collector.collect()

            for snapshot in snapshots:
                product = self._upsert_product(source, snapshot)
                previous = self._latest_history(product.id)
                history = PriceHistory(
                    product_id=product.id,
                    price=snapshot.price,
                    currency=snapshot.currency,
                    availability=snapshot.availability,
                    collected_at=snapshot.collected_at or datetime.now(timezone.utc),
                )
                self.db.add(history)

                alerts.extend(self._detect_alerts(product, previous, snapshot))

            run.status = "success"
            run.finished_at = datetime.now(timezone.utc)
            run.items_collected = len(snapshots)
            run.errors_count = 0
            self.db.commit()

            self.notifier.send_many(alerts)
        except Exception as exc:
            self.db.rollback()
            run = self.db.get(CollectionRun, run.id)
            if run is None:
                raise
            run.status = "failed"
            run.finished_at = datetime.now(timezone.utc)
            run.errors_count = 1
            run.error_message = str(exc)
            self.db.commit()

        self.db.refresh(run)
        return run

    def _upsert_product(self, source: Source, snapshot: ProductSnapshot) -> Product:
        product = self.db.scalar(
            select(Product).where(
                Product.source_id == source.id,
                Product.external_id == snapshot.external_id,
            )
        )

        normalized_name = normalize_product_name(snapshot.name)
        if product is None:
            product = Product(
                source_id=source.id,
                external_id=snapshot.external_id,
                name=snapshot.name,
                normalized_name=normalized_name,
                category=snapshot.category,
                brand=snapshot.brand,
                url=snapshot.url,
            )
            self.db.add(product)
            self.db.flush()
        else:
            product.name = snapshot.name
            product.normalized_name = normalized_name
            product.category = snapshot.category
            product.brand = snapshot.brand
            product.url = snapshot.url

        return product

    def _latest_history(self, product_id: int) -> PriceHistory | None:
        return self.db.scalar(
            select(PriceHistory)
            .where(PriceHistory.product_id == product_id)
            .order_by(PriceHistory.collected_at.desc(), PriceHistory.id.desc())
            .limit(1)
        )

    def _detect_alerts(
        self,
        product: Product,
        previous: PriceHistory | None,
        snapshot: ProductSnapshot,
    ) -> list[PriceAlert]:
        if previous is None:
            return []

        alerts: list[PriceAlert] = []
        old_price = Decimal(previous.price)
        new_price = Decimal(snapshot.price)
        threshold = Decimal(str(self.settings.price_change_threshold_percent))

        if old_price > 0:
            change_percent = ((new_price - old_price) / old_price * Decimal("100")).quantize(
                Decimal("0.01")
            )
            if change_percent <= -threshold:
                alerts.append(
                    PriceAlert(
                        product_id=product.id,
                        product=product,
                        alert_type="PRICE_DROP",
                        old_value=str(old_price),
                        new_value=str(new_price),
                        change_percent=change_percent,
                    )
                )
            elif change_percent >= threshold:
                alerts.append(
                    PriceAlert(
                        product_id=product.id,
                        product=product,
                        alert_type="PRICE_INCREASE",
                        old_value=str(old_price),
                        new_value=str(new_price),
                        change_percent=change_percent,
                    )
                )

        if previous.availability and not snapshot.availability:
            alerts.append(
                PriceAlert(
                    product_id=product.id,
                    product=product,
                    alert_type="OUT_OF_STOCK",
                    old_value="in_stock",
                    new_value="out_of_stock",
                    change_percent=None,
                )
            )

        self.db.add_all(alerts)
        return alerts

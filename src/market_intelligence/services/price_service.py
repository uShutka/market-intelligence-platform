from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy.orm import Session

from market_intelligence.collectors.registry import build_collector
from market_intelligence.config import Settings, get_settings
from market_intelligence.database.models import CollectionRun, PriceAlert, PriceHistory, Product, Source
from market_intelligence.repositories.price_repository import PriceRepository
from market_intelligence.repositories.product_repository import ProductRepository
from market_intelligence.repositories.raw_repository import RawSnapshotRepository
from market_intelligence.repositories.source_repository import SourceRepository
from market_intelligence.schemas import ProductSnapshot
from market_intelligence.alerts.telegram import TelegramNotifier
from market_intelligence.validation.product_validator import SnapshotValidationError, validate_snapshot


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
        self.sources = SourceRepository(db)
        self.products = ProductRepository(db)
        self.prices = PriceRepository(db)
        self.raw_snapshots = RawSnapshotRepository(db)

    def run(self, source_id: int | None = None) -> list[CollectionRun]:
        sources = self.sources.active_sources(source_id)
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
            errors_count = 0
            seen_external_ids: set[str] = set()

            for snapshot in snapshots:
                try:
                    validate_snapshot(snapshot)
                    if snapshot.external_id in seen_external_ids:
                        raise SnapshotValidationError(
                            f"duplicate external_id in collection batch: {snapshot.external_id}"
                        )
                    seen_external_ids.add(snapshot.external_id)
                    self.raw_snapshots.record(source.id, snapshot, validation_status="valid")
                except SnapshotValidationError as exc:
                    self.raw_snapshots.record(
                        source.id,
                        snapshot,
                        validation_status="invalid",
                        validation_errors=str(exc),
                    )
                    errors_count += 1
                    continue

                product = self.products.upsert_from_snapshot(source, snapshot)
                previous = self.prices.latest_history(product.id)
                self.prices.add_history(product, snapshot)

                alerts.extend(self._detect_alerts(product, previous, snapshot))

            run.status = "success" if errors_count == 0 else "partial_success"
            run.finished_at = datetime.now(timezone.utc)
            run.items_collected = len(snapshots)
            run.errors_count = errors_count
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

        self.prices.add_alerts(alerts)
        return alerts

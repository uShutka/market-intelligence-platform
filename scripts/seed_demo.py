from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select

from market_intelligence.database.models import (
    Base,
    CollectionRun,
    PriceAlert,
    PriceHistory,
    Product,
    RawProductSnapshot,
    Source,
)
from market_intelligence.database.seed import seed_default_sources
from market_intelligence.database.session import SessionLocal, engine
from market_intelligence.services.normalization import normalize_product_name


BASE_TIME = datetime(2026, 5, 30, 9, 0, tzinfo=timezone.utc)

FIXTURES = [
    (
        "Competitor A",
        "comp-3001",
        "NovaPhone X1 128GB",
        "electronics",
        "Nova",
        "https://competitor-a.example/catalog/comp-3001",
        [(4, "760.00", True), (3, "755.00", True), (1, "740.00", True), (0, "735.00", True)],
    ),
    (
        "Marketplace B",
        "mkt-2001",
        "NovaPhone X1 128GB",
        "electronics",
        "Nova",
        "https://marketplace-b.example/item/mkt-2001",
        [(4, "730.00", True), (3, "701.00", True), (1, "679.00", True), (0, "679.00", True)],
    ),
    (
        "Supplier CSV",
        "sup-4001",
        "NovaPhone X1 128GB",
        "electronics",
        "Nova",
        "https://supplier.example/products/sup-4001",
        [(4, "690.00", True), (3, "665.00", True), (1, "650.00", True), (0, "650.00", True)],
    ),
    (
        "Mock Partner API",
        "mock-1003",
        "AeroBook Pro 14",
        "electronics",
        "Aero",
        "https://mock-api.example/products/mock-1003",
        [(4, "1560.00", True), (3, "1499.00", True), (1, "1510.00", True), (0, "1399.00", False)],
    ),
    (
        "Competitor A",
        "comp-3002",
        "Orbit Wireless Earbuds",
        "accessories",
        "Orbit",
        "https://competitor-a.example/catalog/comp-3002",
        [(4, "84.00", True), (3, "93.00", True), (1, "84.00", True), (0, "96.00", True)],
    ),
    (
        "Marketplace B",
        "mkt-2002",
        "Orbit Wireless Earbuds",
        "accessories",
        "Orbit",
        "https://marketplace-b.example/item/mkt-2002",
        [(4, "91.00", True), (3, "88.00", True), (1, "74.50", True), (0, "74.50", True)],
    ),
    (
        "Supplier CSV",
        "sup-4002",
        "Orbit Wireless Earbuds",
        "accessories",
        "Orbit",
        "https://supplier.example/products/sup-4002",
        [(4, "89.00", True), (3, "82.00", True), (1, "98.00", True), (0, "82.00", False)],
    ),
    (
        "Marketplace B",
        "mkt-2003",
        "CarryPro Laptop Sleeve",
        "accessories",
        "CarryPro",
        "https://marketplace-b.example/item/mkt-2003",
        [(4, "42.00", True), (3, "38.00", True), (1, "38.00", True), (0, "29.00", True)],
    ),
    (
        "Supplier CSV",
        "sup-4003",
        "CarryPro Laptop Sleeve",
        "accessories",
        "CarryPro",
        "https://supplier.example/products/sup-4003",
        [(4, "36.00", True), (3, "35.00", True), (1, "35.00", True), (0, "35.00", True)],
    ),
]


def main() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_default_sources(db)
        if db.scalar(select(PriceHistory.id).limit(1)):
            print("Demo data already exists.")
            return

        source_by_name = {source.name: source for source in db.scalars(select(Source)).all()}
        run_counts: dict[tuple[int, datetime], int] = {}

        for source_name, external_id, name, category, brand, url, history in FIXTURES:
            source = source_by_name[source_name]
            product = Product(
                source_id=source.id,
                external_id=external_id,
                name=name,
                normalized_name=normalize_product_name(name),
                category=category,
                brand=brand,
                url=url,
            )
            db.add(product)
            db.flush()

            previous_price: Decimal | None = None
            previous_availability: bool | None = None
            for days_ago, price, availability in history:
                collected_at = BASE_TIME - timedelta(days=days_ago)
                db.add(
                    PriceHistory(
                        product_id=product.id,
                        price=Decimal(price),
                        currency="USD",
                        availability=availability,
                        collected_at=collected_at,
                    )
                )
                db.add(
                    RawProductSnapshot(
                        source_id=source.id,
                        external_id=external_id,
                        payload={
                            "external_id": external_id,
                            "name": name,
                            "category": category,
                            "brand": brand,
                            "price": price,
                            "currency": "USD",
                            "availability": availability,
                            "url": url,
                        },
                        validation_status="valid",
                        collected_at=collected_at,
                    )
                )
                run_key = (source.id, collected_at)
                run_counts[run_key] = run_counts.get(run_key, 0) + 1

                if previous_price is not None:
                    change = ((Decimal(price) - previous_price) / previous_price * Decimal("100")).quantize(
                        Decimal("0.01")
                    )
                    if change <= Decimal("-10"):
                        db.add(
                            PriceAlert(
                                product_id=product.id,
                                alert_type="PRICE_DROP",
                                old_value=str(previous_price),
                                new_value=price,
                                change_percent=change,
                                created_at=collected_at,
                            )
                        )
                    elif change >= Decimal("10"):
                        db.add(
                            PriceAlert(
                                product_id=product.id,
                                alert_type="PRICE_INCREASE",
                                old_value=str(previous_price),
                                new_value=price,
                                change_percent=change,
                                created_at=collected_at,
                            )
                        )

                if previous_availability and not availability:
                    db.add(
                        PriceAlert(
                            product_id=product.id,
                            alert_type="OUT_OF_STOCK",
                            old_value="in_stock",
                            new_value="out_of_stock",
                            created_at=collected_at,
                        )
                    )

                previous_price = Decimal(price)
                previous_availability = availability

        for (source_id, started_at), count in run_counts.items():
            db.add(
                CollectionRun(
                    source_id=source_id,
                    started_at=started_at,
                    finished_at=started_at + timedelta(minutes=2),
                    status="success",
                    items_collected=count,
                    errors_count=0,
                )
            )

        failed_source = source_by_name["Competitor A"]
        db.add(
            CollectionRun(
                source_id=failed_source.id,
                started_at=BASE_TIME - timedelta(days=2),
                finished_at=BASE_TIME - timedelta(days=2, minutes=-3),
                status="failed",
                items_collected=0,
                errors_count=1,
                error_message="Timeout while waiting for product cards",
            )
        )

        db.commit()
        print("Demo data seeded.")
    finally:
        db.close()


if __name__ == "__main__":
    main()

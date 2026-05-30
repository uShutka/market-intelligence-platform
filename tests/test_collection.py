from decimal import Decimal

from sqlalchemy import func, select

from market_intelligence.database.models import PriceAlert, PriceHistory, Product, RawProductSnapshot, Source
from market_intelligence.services.price_service import CollectionService
from market_intelligence.services.normalization import normalize_product_name


def test_csv_collection_creates_products_and_price_history(db_session):
    source = Source(name="CSV Test Supplier", type="csv", base_url="data/supplier_prices.csv")
    db_session.add(source)
    db_session.commit()

    runs = CollectionService(db_session).run(source_id=source.id)

    assert len(runs) == 1
    assert runs[0].status == "success"
    assert runs[0].items_collected == 4
    assert db_session.scalar(select(func.count(Product.id))) == 4
    assert db_session.scalar(select(func.count(PriceHistory.id))) == 4
    assert db_session.scalar(select(func.count(RawProductSnapshot.id))) == 4


def test_collection_detects_price_drop_and_out_of_stock(db_session):
    source = Source(name="CSV Alert Supplier", type="csv", base_url="data/supplier_prices.csv")
    db_session.add(source)
    db_session.flush()
    product = Product(
        source_id=source.id,
        external_id="sup-4002",
        name="Orbit Wireless Earbuds",
        normalized_name=normalize_product_name("Orbit Wireless Earbuds"),
        category="accessories",
        brand="Orbit",
        url=None,
    )
    db_session.add(product)
    db_session.flush()
    db_session.add(
        PriceHistory(
            product_id=product.id,
            price=Decimal("110.00"),
            currency="USD",
            availability=True,
        )
    )
    db_session.commit()

    CollectionService(db_session).run(source_id=source.id)
    alerts = db_session.scalars(select(PriceAlert).order_by(PriceAlert.alert_type)).all()

    assert {alert.alert_type for alert in alerts} == {"OUT_OF_STOCK", "PRICE_DROP"}

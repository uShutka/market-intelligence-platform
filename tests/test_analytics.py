from datetime import datetime, timedelta, timezone
from decimal import Decimal

from market_intelligence.database.models import CollectionRun, PriceHistory, Product, Source
from market_intelligence.services.analytics_service import AnalyticsService
from market_intelligence.services.normalization import normalize_product_name


def create_product(db_session, source, external_id, name, category, prices):
    product = Product(
        source_id=source.id,
        external_id=external_id,
        name=name,
        normalized_name=normalize_product_name(name),
        category=category,
        brand="Nova",
        url=None,
    )
    db_session.add(product)
    db_session.flush()

    base_time = datetime.now(timezone.utc)
    for index, price in enumerate(prices):
        db_session.add(
            PriceHistory(
                product_id=product.id,
                price=Decimal(price),
                currency="USD",
                availability=True,
                collected_at=base_time + timedelta(hours=index),
            )
        )
    return product


def test_analytics_returns_competitor_index_and_price_movements(db_session):
    expensive_source = Source(name="Competitor A", type="competitor_site")
    cheaper_source = Source(name="Marketplace B", type="marketplace")
    db_session.add_all([expensive_source, cheaper_source])
    db_session.flush()

    create_product(
        db_session,
        expensive_source,
        "a-1",
        "NovaPhone X1 128GB",
        "electronics",
        ["700.00", "770.00"],
    )
    create_product(
        db_session,
        cheaper_source,
        "b-1",
        "NovaPhone X1 128GB",
        "electronics",
        ["700.00", "630.00"],
    )
    db_session.add(
        CollectionRun(
            source_id=expensive_source.id,
            status="success",
            items_collected=1,
            errors_count=0,
        )
    )
    db_session.commit()

    analytics = AnalyticsService(db_session)

    competitor_index = analytics.competitor_price_index()
    drops = analytics.top_price_changes("drop")
    growth = analytics.top_price_changes("growth")
    underpriced = analytics.market_outliers("underpriced")
    overpriced = analytics.market_outliers("overpriced")
    collected = analytics.items_collected_by_day()

    assert competitor_index[0]["source_name"] == "Marketplace B"
    assert drops[0]["change_percent"] == -10.0
    assert growth[0]["change_percent"] == 10.0
    assert underpriced[0]["source_name"] == "Marketplace B"
    assert overpriced[0]["source_name"] == "Competitor A"
    assert collected[0]["items_collected"] == 1

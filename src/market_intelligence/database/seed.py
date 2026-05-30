from sqlalchemy import select
from sqlalchemy.orm import Session

from market_intelligence.database.models import Source


DEFAULT_SOURCES = [
    {
        "name": "Competitor A",
        "type": "competitor_site",
        "base_url": "https://competitor-a.example/catalog",
    },
    {
        "name": "Marketplace B",
        "type": "marketplace",
        "base_url": "https://marketplace-b.example/api/products",
    },
    {
        "name": "Mock Partner API",
        "type": "mock_api",
        "base_url": None,
    },
    {
        "name": "Supplier CSV",
        "type": "csv",
        "base_url": "data/supplier_prices.csv",
    },
]


def seed_default_sources(db: Session) -> None:
    existing_names = set(db.scalars(select(Source.name)).all())
    for source_data in DEFAULT_SOURCES:
        if source_data["name"] not in existing_names:
            db.add(Source(**source_data, is_active=True))
    db.commit()

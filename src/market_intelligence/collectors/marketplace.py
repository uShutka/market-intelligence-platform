import httpx

from market_intelligence.collectors.base import Collector
from market_intelligence.schemas import ProductSnapshot


DEMO_MARKETPLACE_PAYLOAD = [
    {
        "external_id": "mkt-2001",
        "name": "NovaPhone X1 128GB",
        "category": "electronics",
        "brand": "Nova",
        "price": "679.00",
        "currency": "USD",
        "availability": True,
        "url": "https://marketplace-b.example/item/mkt-2001",
    },
    {
        "external_id": "mkt-2002",
        "name": "Orbit Wireless Earbuds",
        "category": "accessories",
        "brand": "Orbit",
        "price": "74.50",
        "currency": "USD",
        "availability": True,
        "url": "https://marketplace-b.example/item/mkt-2002",
    },
    {
        "external_id": "mkt-2003",
        "name": "CarryPro Laptop Sleeve",
        "category": "accessories",
        "brand": "CarryPro",
        "price": "29.00",
        "currency": "USD",
        "availability": True,
        "url": "https://marketplace-b.example/item/mkt-2003",
    },
]


class MarketplaceCollector(Collector):
    def collect(self) -> list[ProductSnapshot]:
        if self.source.base_url and self.source.base_url.startswith(("http://", "https://")):
            response = httpx.get(self.source.base_url, timeout=20)
            response.raise_for_status()
            payload = response.json()
        else:
            payload = DEMO_MARKETPLACE_PAYLOAD

        return [ProductSnapshot(**item) for item in payload]

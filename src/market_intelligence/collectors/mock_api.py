import httpx

from market_intelligence.collectors.base import Collector
from market_intelligence.schemas import ProductSnapshot


DEMO_MOCK_API_PAYLOAD = [
    {
        "external_id": "mock-1001",
        "name": "NovaPhone X1 128GB",
        "category": "electronics",
        "brand": "Nova",
        "price": "699.00",
        "currency": "USD",
        "availability": True,
        "url": "https://mock-api.example/products/mock-1001",
    },
    {
        "external_id": "mock-1002",
        "name": "Orbit Wireless Earbuds",
        "category": "accessories",
        "brand": "Orbit",
        "price": "89.00",
        "currency": "USD",
        "availability": True,
        "url": "https://mock-api.example/products/mock-1002",
    },
    {
        "external_id": "mock-1003",
        "name": "AeroBook Pro 14",
        "category": "electronics",
        "brand": "Aero",
        "price": "1399.00",
        "currency": "USD",
        "availability": False,
        "url": "https://mock-api.example/products/mock-1003",
    },
]


class MockApiCollector(Collector):
    def collect(self) -> list[ProductSnapshot]:
        if self.source.base_url and self.source.base_url.startswith(("http://", "https://")):
            response = httpx.get(self.source.base_url, timeout=20)
            response.raise_for_status()
            payload = response.json()
        else:
            payload = DEMO_MOCK_API_PAYLOAD

        return [ProductSnapshot(**item) for item in payload]

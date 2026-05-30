from market_intelligence.collectors.base import Collector
from market_intelligence.schemas import ProductSnapshot


DEMO_COMPETITOR_PAYLOAD = [
    {
        "external_id": "comp-3001",
        "name": "NovaPhone X1 128GB",
        "category": "electronics",
        "brand": "Nova",
        "price": "735.00",
        "currency": "USD",
        "availability": True,
        "url": "https://competitor-a.example/catalog/comp-3001",
    },
    {
        "external_id": "comp-3002",
        "name": "Orbit Wireless Earbuds",
        "category": "accessories",
        "brand": "Orbit",
        "price": "96.00",
        "currency": "USD",
        "availability": True,
        "url": "https://competitor-a.example/catalog/comp-3002",
    },
    {
        "external_id": "comp-3003",
        "name": "AeroBook Pro 14",
        "category": "electronics",
        "brand": "Aero",
        "price": "1510.00",
        "currency": "USD",
        "availability": True,
        "url": "https://competitor-a.example/catalog/comp-3003",
    },
]


class CompetitorSiteCollector(Collector):
    def collect(self) -> list[ProductSnapshot]:
        if self.source.base_url and self.source.base_url.startswith(("http://", "https://")):
            try:
                return self._collect_with_playwright(self.source.base_url)
            except Exception:
                if "example" not in self.source.base_url:
                    raise

        return [ProductSnapshot(**item) for item in DEMO_COMPETITOR_PAYLOAD]

    def _collect_with_playwright(self, url: str) -> list[ProductSnapshot]:
        from playwright.sync_api import sync_playwright

        snapshots: list[ProductSnapshot] = []
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(url, wait_until="networkidle", timeout=30_000)
            cards = page.locator("[data-product-card]")
            for index in range(cards.count()):
                card = cards.nth(index)
                snapshots.append(
                    ProductSnapshot(
                        external_id=card.get_attribute("data-external-id") or f"site-{index}",
                        name=card.locator("[data-name]").inner_text().strip(),
                        category=card.get_attribute("data-category") or "unknown",
                        brand=card.get_attribute("data-brand"),
                        price=card.locator("[data-price]").inner_text().strip().replace("$", ""),
                        currency=card.get_attribute("data-currency") or "USD",
                        availability=(card.get_attribute("data-availability") or "true") == "true",
                        url=card.locator("a").first.get_attribute("href"),
                    )
                )
            browser.close()

        return snapshots

from market_intelligence.collectors.base import Collector
from market_intelligence.collectors.competitor_site import CompetitorSiteCollector
from market_intelligence.collectors.csv_supplier import CsvSupplierCollector
from market_intelligence.collectors.marketplace import MarketplaceCollector
from market_intelligence.collectors.mock_api import MockApiCollector
from market_intelligence.database.models import Source


COLLECTORS: dict[str, type[Collector]] = {
    "competitor_site": CompetitorSiteCollector,
    "marketplace": MarketplaceCollector,
    "mock_api": MockApiCollector,
    "csv": CsvSupplierCollector,
}


def build_collector(source: Source) -> Collector:
    collector_class = COLLECTORS.get(source.type)
    if collector_class is None:
        raise ValueError(f"Unsupported source type: {source.type}")
    return collector_class(source)

from app.collectors.base import Collector
from app.collectors.competitor_site import CompetitorSiteCollector
from app.collectors.csv_supplier import CsvSupplierCollector
from app.collectors.marketplace import MarketplaceCollector
from app.collectors.mock_api import MockApiCollector
from app.db.models import Source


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

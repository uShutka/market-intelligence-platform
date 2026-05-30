from abc import ABC, abstractmethod

from market_intelligence.database.models import Source
from market_intelligence.schemas import ProductSnapshot


class Collector(ABC):
    def __init__(self, source: Source):
        self.source = source

    @abstractmethod
    def collect(self) -> list[ProductSnapshot]:
        """Collect product snapshots from an external source."""

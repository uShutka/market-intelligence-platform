from abc import ABC, abstractmethod

from app.db.models import Source
from app.schemas import ProductSnapshot


class Collector(ABC):
    def __init__(self, source: Source):
        self.source = source

    @abstractmethod
    def collect(self) -> list[ProductSnapshot]:
        """Collect product snapshots from an external source."""

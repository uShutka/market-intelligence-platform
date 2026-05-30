from pathlib import Path

import pandas as pd

from market_intelligence.collectors.base import Collector
from market_intelligence.schemas import ProductSnapshot


class CsvSupplierCollector(Collector):
    def collect(self) -> list[ProductSnapshot]:
        path = Path(self.source.base_url or "data/supplier_prices.csv")
        if not path.exists():
            raise FileNotFoundError(f"CSV supplier file does not exist: {path}")

        frame = pd.read_csv(path)
        required_columns = {
            "external_id",
            "name",
            "category",
            "price",
            "currency",
            "availability",
        }
        missing = required_columns - set(frame.columns)
        if missing:
            raise ValueError(f"CSV supplier file is missing columns: {sorted(missing)}")

        snapshots: list[ProductSnapshot] = []
        for row in frame.to_dict(orient="records"):
            snapshots.append(
                ProductSnapshot(
                    external_id=str(row["external_id"]),
                    name=str(row["name"]),
                    category=str(row["category"]),
                    brand=str(row["brand"]) if "brand" in row and pd.notna(row["brand"]) else None,
                    price=row["price"],
                    currency=str(row["currency"]).upper(),
                    availability=self._parse_availability(row["availability"]),
                    url=str(row["url"]) if "url" in row and pd.notna(row["url"]) else None,
                )
            )
        return snapshots

    @staticmethod
    def _parse_availability(value) -> bool:
        if isinstance(value, bool):
            return value
        if pd.isna(value):
            return False
        return str(value).strip().lower() in {"1", "true", "yes", "available", "in_stock"}

from __future__ import annotations

from decimal import Decimal

from market_intelligence.schemas import ProductSnapshot


class SnapshotValidationError(ValueError):
    pass


def validate_snapshot(snapshot: ProductSnapshot) -> None:
    errors: list[str] = []
    if not snapshot.external_id.strip():
        errors.append("external_id is empty")
    if not snapshot.name.strip():
        errors.append("name is empty")
    if not snapshot.category.strip():
        errors.append("category is empty")
    if Decimal(snapshot.price) < 0:
        errors.append("price must be non-negative")
    if len(snapshot.currency) != 3 or not snapshot.currency.isalpha():
        errors.append("currency must be a 3-letter ISO code")

    if errors:
        raise SnapshotValidationError("; ".join(errors))


def validate_batch(snapshots: list[ProductSnapshot]) -> None:
    seen: set[str] = set()
    for snapshot in snapshots:
        validate_snapshot(snapshot)
        key = snapshot.external_id.strip()
        if key in seen:
            raise SnapshotValidationError(f"duplicate external_id in batch: {key}")
        seen.add(key)

from decimal import Decimal

import pytest

from market_intelligence.schemas import ProductSnapshot
from market_intelligence.validation.product_validator import (
    SnapshotValidationError,
    validate_batch,
    validate_snapshot,
)


def test_validate_snapshot_rejects_empty_product_name():
    snapshot = ProductSnapshot(
        external_id="bad-1",
        name=" ",
        category="electronics",
        price=Decimal("10.00"),
        currency="USD",
        availability=True,
    )

    with pytest.raises(SnapshotValidationError):
        validate_snapshot(snapshot)


def test_validate_batch_rejects_duplicate_external_ids():
    snapshot = ProductSnapshot(
        external_id="dup-1",
        name="NovaPhone X1",
        category="electronics",
        price=Decimal("10.00"),
        currency="USD",
        availability=True,
    )

    with pytest.raises(SnapshotValidationError):
        validate_batch([snapshot, snapshot])

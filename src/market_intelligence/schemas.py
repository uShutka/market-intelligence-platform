from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class SourceCreate(BaseModel):
    name: str
    type: str
    base_url: str | None = None
    is_active: bool = True


class SourceRead(SourceCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class ProductRead(BaseModel):
    id: int
    external_id: str
    source_id: int
    name: str
    normalized_name: str
    category: str
    brand: str | None
    url: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PriceHistoryRead(BaseModel):
    id: int
    product_id: int
    price: Decimal
    currency: str
    availability: bool
    collected_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RawProductSnapshotRead(BaseModel):
    id: int
    source_id: int
    external_id: str | None
    payload: dict
    validation_status: str
    validation_errors: str | None
    collected_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PriceAlertRead(BaseModel):
    id: int
    product_id: int
    alert_type: str
    old_value: str | None
    new_value: str | None
    change_percent: Decimal | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CollectionRunRead(BaseModel):
    id: int
    source_id: int
    started_at: datetime
    finished_at: datetime | None
    status: str
    items_collected: int
    errors_count: int
    error_message: str | None

    model_config = ConfigDict(from_attributes=True)


class ProductSnapshot(BaseModel):
    external_id: str
    name: str
    category: str
    price: Decimal = Field(ge=0)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    availability: bool = True
    brand: str | None = None
    url: str | None = None
    collected_at: datetime | None = None


class AnalyticsRow(BaseModel):
    metric: str | None = None
    label: str
    value: float
    extra: dict | None = None


class CollectionRequest(BaseModel):
    source_id: int | None = None

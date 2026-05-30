from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from market_intelligence.database.models import (
    CollectionRun,
    PriceAlert,
    PriceHistory,
    Product,
    RawProductSnapshot,
    Source,
)
from market_intelligence.database.session import get_db
from market_intelligence.schemas import (
    CollectionRequest,
    CollectionRunRead,
    PriceAlertRead,
    PriceHistoryRead,
    ProductRead,
    RawProductSnapshotRead,
    SourceCreate,
    SourceRead,
)
from market_intelligence.services.analytics_service import AnalyticsService
from market_intelligence.services.price_service import CollectionService

router = APIRouter()


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.get("/sources", response_model=list[SourceRead])
def list_sources(db: Session = Depends(get_db)) -> list[Source]:
    return list(db.scalars(select(Source).order_by(Source.name)).all())


@router.post("/sources", response_model=SourceRead, status_code=201)
def create_source(payload: SourceCreate, db: Session = Depends(get_db)) -> Source:
    source = Source(**payload.model_dump())
    db.add(source)
    db.commit()
    db.refresh(source)
    return source


@router.get("/products", response_model=list[ProductRead])
def list_products(
    source_id: int | None = None,
    category: str | None = None,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> list[Product]:
    query = select(Product).order_by(Product.name).offset(offset).limit(limit)
    if source_id is not None:
        query = query.where(Product.source_id == source_id)
    if category is not None:
        query = query.where(Product.category == category)
    return list(db.scalars(query).all())


@router.get("/products/{product_id}/history", response_model=list[PriceHistoryRead])
def product_history(product_id: int, db: Session = Depends(get_db)) -> list[PriceHistory]:
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return list(
        db.scalars(
            select(PriceHistory)
            .where(PriceHistory.product_id == product_id)
            .order_by(PriceHistory.collected_at.desc())
        ).all()
    )


@router.get("/alerts", response_model=list[PriceAlertRead])
def list_alerts(
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
) -> list[PriceAlert]:
    return list(
        db.scalars(select(PriceAlert).order_by(PriceAlert.created_at.desc()).limit(limit)).all()
    )


@router.get("/collections/runs", response_model=list[CollectionRunRead])
def list_collection_runs(
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
) -> list[CollectionRun]:
    return list(
        db.scalars(
            select(CollectionRun)
            .order_by(CollectionRun.started_at.desc(), CollectionRun.id.desc())
            .limit(limit)
        ).all()
    )


@router.get("/raw-snapshots", response_model=list[RawProductSnapshotRead])
def list_raw_snapshots(
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
) -> list[RawProductSnapshot]:
    return list(
        db.scalars(
            select(RawProductSnapshot)
            .order_by(RawProductSnapshot.collected_at.desc(), RawProductSnapshot.id.desc())
            .limit(limit)
        ).all()
    )


@router.post("/collections/run", response_model=list[CollectionRunRead])
def run_collection(payload: CollectionRequest, db: Session = Depends(get_db)) -> list:
    try:
        return CollectionService(db).run(source_id=payload.source_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/analytics/category-average")
def category_average(db: Session = Depends(get_db)) -> list[dict]:
    return AnalyticsService(db).average_price_by_category()


@router.get("/analytics/competitor-index")
def competitor_index(db: Session = Depends(get_db)) -> list[dict]:
    return AnalyticsService(db).competitor_price_index()


@router.get("/analytics/top-price-drops")
def top_price_drops(
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
) -> list[dict]:
    return AnalyticsService(db).top_price_changes("drop", limit=limit)


@router.get("/analytics/top-price-growth")
def top_price_growth(
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
) -> list[dict]:
    return AnalyticsService(db).top_price_changes("growth", limit=limit)


@router.get("/analytics/anomalies")
def anomalous_prices(
    limit: int = Query(default=25, ge=1, le=200),
    db: Session = Depends(get_db),
) -> list[dict]:
    return AnalyticsService(db).anomalous_prices(limit=limit)


@router.get("/analytics/underpriced")
def underpriced_products(
    limit: int = Query(default=25, ge=1, le=200),
    db: Session = Depends(get_db),
) -> list[dict]:
    return AnalyticsService(db).market_outliers("underpriced", limit=limit)


@router.get("/analytics/overpriced")
def overpriced_products(
    limit: int = Query(default=25, ge=1, le=200),
    db: Session = Depends(get_db),
) -> list[dict]:
    return AnalyticsService(db).market_outliers("overpriced", limit=limit)


@router.get("/analytics/out-of-stock-share")
def out_of_stock_share(db: Session = Depends(get_db)) -> list[dict]:
    return AnalyticsService(db).out_of_stock_share()


@router.get("/analytics/items-by-day")
def items_by_day(db: Session = Depends(get_db)) -> list[dict]:
    return AnalyticsService(db).items_collected_by_day()


@router.get("/analytics/collection-errors")
def collection_errors(db: Session = Depends(get_db)) -> list[dict]:
    return AnalyticsService(db).collection_errors_by_source()


@router.get("/analytics/unstable-categories")
def unstable_categories(db: Session = Depends(get_db)) -> list[dict]:
    return AnalyticsService(db).unstable_categories()


@router.get("/analytics/summary")
def summary(db: Session = Depends(get_db)) -> dict:
    return {"insights": AnalyticsService(db).summary_insights()}

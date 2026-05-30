from sqlalchemy import select
from sqlalchemy.orm import Session

from market_intelligence.database.models import Product, Source
from market_intelligence.schemas import ProductSnapshot
from market_intelligence.services.normalization import normalize_product_name


class ProductRepository:
    def __init__(self, db: Session):
        self.db = db

    def upsert_from_snapshot(self, source: Source, snapshot: ProductSnapshot) -> Product:
        product = self.db.scalar(
            select(Product).where(
                Product.source_id == source.id,
                Product.external_id == snapshot.external_id,
            )
        )
        normalized_name = normalize_product_name(snapshot.name)

        if product is None:
            product = Product(
                source_id=source.id,
                external_id=snapshot.external_id,
                name=snapshot.name,
                normalized_name=normalized_name,
                category=snapshot.category,
                brand=snapshot.brand,
                url=snapshot.url,
            )
            self.db.add(product)
            self.db.flush()
            return product

        product.name = snapshot.name
        product.normalized_name = normalized_name
        product.category = snapshot.category
        product.brand = snapshot.brand
        product.url = snapshot.url
        return product

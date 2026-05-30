from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.db.models import CollectionRun, PriceHistory, Product, Source


class AnalyticsService:
    def __init__(self, db: Session, settings: Settings | None = None):
        self.db = db
        self.settings = settings or get_settings()

    def price_history_frame(self):
        import pandas as pd

        rows = self.db.execute(
            select(PriceHistory, Product, Source)
            .join(Product, PriceHistory.product_id == Product.id)
            .join(Source, Product.source_id == Source.id)
        ).all()

        data = [
            {
                "history_id": history.id,
                "product_id": product.id,
                "external_id": product.external_id,
                "name": product.name,
                "normalized_name": product.normalized_name,
                "category": product.category,
                "brand": product.brand,
                "source_id": source.id,
                "source_name": source.name,
                "source_type": source.type,
                "price": float(history.price),
                "currency": history.currency,
                "availability": bool(history.availability),
                "collected_at": history.collected_at,
            }
            for history, product, source in rows
        ]
        return pd.DataFrame(data)

    def latest_prices_frame(self):
        frame = self.price_history_frame()
        if frame.empty:
            return frame
        frame = frame.sort_values(["product_id", "collected_at", "history_id"])
        return frame.drop_duplicates("product_id", keep="last")

    def average_price_by_category(self) -> list[dict]:
        latest = self.latest_prices_frame()
        if latest.empty:
            return []
        grouped = (
            latest.groupby("category", as_index=False)
            .agg(avg_price=("price", "mean"), products=("product_id", "count"))
            .sort_values("avg_price", ascending=False)
        )
        return grouped.round({"avg_price": 2}).to_dict(orient="records")

    def competitor_price_index(self) -> list[dict]:
        latest = self.latest_prices_frame()
        if latest.empty:
            return []

        latest = latest.copy()
        latest["market_median"] = latest.groupby("normalized_name")["price"].transform("median")
        latest = latest[latest["market_median"] > 0]
        latest["price_index"] = latest["price"] / latest["market_median"] * 100
        grouped = (
            latest.groupby("source_name", as_index=False)
            .agg(price_index=("price_index", "mean"), products=("product_id", "count"))
            .sort_values("price_index")
        )
        return grouped.round({"price_index": 2}).to_dict(orient="records")

    def top_price_changes(self, direction: str, limit: int = 10) -> list[dict]:
        frame = self.price_history_frame()
        if frame.empty:
            return []

        frame = frame.sort_values(["product_id", "collected_at", "history_id"]).copy()
        frame["previous_price"] = frame.groupby("product_id")["price"].shift(1)
        latest = frame.dropna(subset=["previous_price"]).groupby("product_id", as_index=False).tail(1)
        latest = latest[latest["previous_price"] > 0].copy()
        if latest.empty:
            return []

        latest["change_percent"] = (
            (latest["price"] - latest["previous_price"]) / latest["previous_price"] * 100
        )
        if direction == "drop":
            latest = latest[latest["change_percent"] < 0].sort_values("change_percent")
        else:
            latest = latest[latest["change_percent"] > 0].sort_values(
                "change_percent", ascending=False
            )

        columns = [
            "name",
            "category",
            "source_name",
            "previous_price",
            "price",
            "change_percent",
            "availability",
        ]
        return latest.head(limit).round({"previous_price": 2, "price": 2, "change_percent": 2})[
            columns
        ].to_dict(orient="records")

    def anomalous_prices(self, limit: int = 25) -> list[dict]:
        latest = self.latest_prices_frame()
        if latest.empty:
            return []

        latest = latest.copy()
        latest["category_median"] = latest.groupby("category")["price"].transform("median")
        latest["category_std"] = latest.groupby("category")["price"].transform("std").fillna(0)
        latest["z_score"] = 0.0
        non_zero_std = latest["category_std"] > 0
        latest.loc[non_zero_std, "z_score"] = (
            latest.loc[non_zero_std, "price"] - latest.loc[non_zero_std, "category_median"]
        ) / latest.loc[non_zero_std, "category_std"]
        latest["ratio_to_category_median"] = latest["price"] / latest["category_median"]

        anomalies = latest[
            (latest["z_score"].abs() >= self.settings.anomaly_zscore_threshold)
            | (latest["ratio_to_category_median"] <= 0.75)
            | (latest["ratio_to_category_median"] >= 1.25)
        ].copy()
        anomalies["abs_z_score"] = anomalies["z_score"].abs()
        anomalies = anomalies.sort_values(["abs_z_score", "ratio_to_category_median"], ascending=False)
        columns = [
            "name",
            "category",
            "source_name",
            "price",
            "category_median",
            "ratio_to_category_median",
            "z_score",
            "availability",
        ]
        return anomalies.head(limit).round(
            {"price": 2, "category_median": 2, "ratio_to_category_median": 2, "z_score": 2}
        )[columns].to_dict(orient="records")

    def out_of_stock_share(self) -> list[dict]:
        latest = self.latest_prices_frame()
        if latest.empty:
            return []
        grouped = (
            latest.groupby("source_name", as_index=False)
            .agg(products=("product_id", "count"), out_of_stock=("availability", lambda x: (~x).sum()))
            .sort_values("out_of_stock", ascending=False)
        )
        grouped["out_of_stock_share"] = grouped["out_of_stock"] / grouped["products"] * 100
        return grouped.round({"out_of_stock_share": 2}).to_dict(orient="records")

    def items_collected_by_day(self) -> list[dict]:
        import pandas as pd

        rows = self.db.execute(
            select(CollectionRun, Source).join(Source, CollectionRun.source_id == Source.id)
        ).all()
        if not rows:
            return []

        frame = pd.DataFrame(
            [
                {
                    "date": run.started_at.date().isoformat(),
                    "source_name": source.name,
                    "items_collected": run.items_collected,
                }
                for run, source in rows
            ]
        )
        grouped = (
            frame.groupby(["date", "source_name"], as_index=False)["items_collected"]
            .sum()
            .sort_values(["date", "source_name"])
        )
        return grouped.to_dict(orient="records")

    def collection_errors_by_source(self) -> list[dict]:
        import pandas as pd

        rows = self.db.execute(
            select(CollectionRun, Source).join(Source, CollectionRun.source_id == Source.id)
        ).all()
        if not rows:
            return []

        frame = pd.DataFrame(
            [
                {
                    "source_name": source.name,
                    "status": run.status,
                    "errors_count": run.errors_count,
                }
                for run, source in rows
            ]
        )
        grouped = (
            frame.groupby("source_name", as_index=False)
            .agg(errors_count=("errors_count", "sum"), failed_runs=("status", lambda x: (x == "failed").sum()))
            .sort_values("errors_count", ascending=False)
        )
        return grouped.to_dict(orient="records")

    def unstable_categories(self) -> list[dict]:
        frame = self.price_history_frame()
        if frame.empty:
            return []

        frame = frame.sort_values(["product_id", "collected_at", "history_id"]).copy()
        frame["price_change"] = frame.groupby("product_id")["price"].pct_change().abs() * 100
        frame = frame.dropna(subset=["price_change"])
        if frame.empty:
            return []

        grouped = (
            frame.groupby("category", as_index=False)
            .agg(avg_abs_change_percent=("price_change", "mean"), max_abs_change_percent=("price_change", "max"))
            .sort_values("avg_abs_change_percent", ascending=False)
        )
        return grouped.round(
            {"avg_abs_change_percent": 2, "max_abs_change_percent": 2}
        ).to_dict(orient="records")

    def summary_insights(self) -> list[str]:
        insights: list[str] = []
        competitor_index = self.competitor_price_index()
        if competitor_index:
            cheapest = competitor_index[0]
            delta = 100 - cheapest["price_index"]
            insights.append(
                f"{cheapest['source_name']} is on average {delta:.1f}% cheaper than the market median."
            )

        drops = self.top_price_changes("drop", limit=10)
        if drops:
            product_count = len(drops)
            noun = "product" if product_count == 1 else "products"
            verb = "shows" if product_count == 1 else "show"
            insights.append(
                f"{product_count} {noun} {verb} a recent price drop, led by {drops[0]['name']} at "
                f"{abs(drops[0]['change_percent']):.1f}%."
            )

        unstable = self.unstable_categories()
        if unstable:
            insights.append(
                f"Category \"{unstable[0]['category']}\" has the highest price volatility "
                f"({unstable[0]['avg_abs_change_percent']:.1f}% average absolute change)."
            )

        anomalies = self.anomalous_prices(limit=100)
        underpriced = [item for item in anomalies if item["ratio_to_category_median"] < 1]
        if underpriced:
            insights.append(
                f"{len(underpriced)} products were detected as underpriced compared to category median."
            )

        out_of_stock = self.out_of_stock_share()
        if out_of_stock:
            worst = out_of_stock[0]
            insights.append(
                f"{worst['source_name']} has the highest out-of-stock share at "
                f"{worst['out_of_stock_share']:.1f}%."
            )

        return insights

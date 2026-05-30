import pandas as pd


def latest_prices(frame: pd.DataFrame) -> pd.DataFrame:
    if frame.empty:
        return frame
    ordered = frame.sort_values(["product_id", "collected_at", "history_id"])
    return ordered.drop_duplicates("product_id", keep="last")


def price_index_by_source(latest: pd.DataFrame) -> pd.DataFrame:
    if latest.empty:
        return latest
    indexed = latest.copy()
    indexed["market_median"] = indexed.groupby("normalized_name")["price"].transform("median")
    indexed = indexed[indexed["market_median"] > 0]
    indexed["price_index"] = indexed["price"] / indexed["market_median"] * 100
    return indexed


def latest_price_changes(frame: pd.DataFrame) -> pd.DataFrame:
    if frame.empty:
        return frame
    ordered = frame.sort_values(["product_id", "collected_at", "history_id"]).copy()
    ordered["previous_price"] = ordered.groupby("product_id")["price"].shift(1)
    latest = ordered.dropna(subset=["previous_price"]).groupby("product_id", as_index=False).tail(1)
    latest = latest[latest["previous_price"] > 0].copy()
    if latest.empty:
        return latest
    latest["change_percent"] = (
        (latest["price"] - latest["previous_price"]) / latest["previous_price"] * 100
    )
    return latest

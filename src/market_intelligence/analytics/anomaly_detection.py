import pandas as pd


def enrich_market_position(latest: pd.DataFrame) -> pd.DataFrame:
    if latest.empty:
        return latest
    enriched = latest.copy()
    enriched["market_median"] = enriched.groupby("normalized_name")["price"].transform("median")
    enriched["category_median"] = enriched.groupby("category")["price"].transform("median")
    enriched["category_std"] = enriched.groupby("category")["price"].transform("std").fillna(0)
    enriched["ratio_to_market_median"] = enriched["price"] / enriched["market_median"]
    enriched["ratio_to_category_median"] = enriched["price"] / enriched["category_median"]
    enriched["z_score"] = 0.0
    non_zero_std = enriched["category_std"] > 0
    enriched.loc[non_zero_std, "z_score"] = (
        enriched.loc[non_zero_std, "price"] - enriched.loc[non_zero_std, "category_median"]
    ) / enriched.loc[non_zero_std, "category_std"]
    return enriched


def detect_anomalies(latest: pd.DataFrame, zscore_threshold: float) -> pd.DataFrame:
    enriched = enrich_market_position(latest)
    if enriched.empty:
        return enriched
    return enriched[
        (enriched["z_score"].abs() >= zscore_threshold)
        | (enriched["ratio_to_category_median"] <= 0.75)
        | (enriched["ratio_to_category_median"] >= 1.25)
    ].copy()


def detect_market_outliers(latest: pd.DataFrame, direction: str, threshold: float) -> pd.DataFrame:
    enriched = enrich_market_position(latest)
    if enriched.empty:
        return enriched
    if direction == "underpriced":
        return enriched[enriched["ratio_to_market_median"] <= (1 - threshold)].copy()
    return enriched[enriched["ratio_to_market_median"] >= (1 + threshold)].copy()

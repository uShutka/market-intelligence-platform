import os

import httpx
import pandas as pd
import plotly.express as px
import streamlit as st

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000").rstrip("/")

st.set_page_config(
    page_title="Market Intelligence",
    layout="wide",
)


@st.cache_data(ttl=30)
def api_get(path: str):
    response = httpx.get(f"{API_BASE_URL}{path}", timeout=15, trust_env=False)
    response.raise_for_status()
    return response.json()


def as_frame(path: str) -> pd.DataFrame:
    payload = api_get(path)
    return pd.DataFrame(payload)


st.title("Market Intelligence & Competitor Analytics Platform")

try:
    summary = api_get("/analytics/summary")["insights"]
    category_average = as_frame("/analytics/category-average")
    competitor_index = as_frame("/analytics/competitor-index")
    drops = as_frame("/analytics/top-price-drops")
    growth = as_frame("/analytics/top-price-growth")
    anomalies = as_frame("/analytics/anomalies")
    underpriced = as_frame("/analytics/underpriced")
    overpriced = as_frame("/analytics/overpriced")
    out_of_stock = as_frame("/analytics/out-of-stock-share")
    items_by_day = as_frame("/analytics/items-by-day")
    collection_errors = as_frame("/analytics/collection-errors")
    unstable_categories = as_frame("/analytics/unstable-categories")
except Exception as exc:
    st.error(f"API is unavailable: {exc}")
    st.stop()

metric_columns = st.columns(4)
metric_columns[0].metric("Business insights", len(summary))
metric_columns[1].metric(
    "Tracked categories",
    0 if category_average.empty else int(category_average["category"].nunique()),
)
metric_columns[2].metric(
    "Detected anomalies",
    0 if anomalies.empty else len(anomalies),
)
metric_columns[3].metric(
    "Collection errors",
    0 if collection_errors.empty else int(collection_errors["errors_count"].sum()),
)

if summary:
    st.subheader("Business Signals")
    for insight in summary:
        st.info(insight)

overview_tab, movements_tab, operations_tab = st.tabs(
    ["Market Overview", "Price Movements", "Collection Reliability"]
)

with overview_tab:
    left, right = st.columns(2)

    with left:
        st.subheader("Average Price By Category")
        if category_average.empty:
            st.caption("No price data collected yet.")
        else:
            st.plotly_chart(
                px.bar(
                    category_average,
                    x="category",
                    y="avg_price",
                    text="avg_price",
                    color="products",
                    color_continuous_scale="Blues",
                ),
                use_container_width=True,
            )

    with right:
        st.subheader("Competitor Price Index")
        if competitor_index.empty:
            st.caption("No competitor index available yet.")
        else:
            st.plotly_chart(
                px.bar(
                    competitor_index,
                    x="source_name",
                    y="price_index",
                    text="price_index",
                    color="price_index",
                    color_continuous_scale="RdYlGn_r",
                ),
                use_container_width=True,
            )

    left, right = st.columns(2)
    with left:
        st.subheader("Anomalous Prices")
        st.dataframe(anomalies, use_container_width=True, hide_index=True)
    with right:
        st.subheader("Market Outliers")
        st.caption("Products priced materially below or above comparable market median.")
        outlier_tabs = st.tabs(["Underpriced", "Overpriced"])
        with outlier_tabs[0]:
            st.dataframe(underpriced, use_container_width=True, hide_index=True)
        with outlier_tabs[1]:
            st.dataframe(overpriced, use_container_width=True, hide_index=True)

    st.subheader("Out Of Stock Share")
    if out_of_stock.empty:
        st.caption("No availability data collected yet.")
    else:
        st.plotly_chart(
            px.bar(
                out_of_stock,
                x="source_name",
                y="out_of_stock_share",
                text="out_of_stock_share",
                color="out_of_stock_share",
                color_continuous_scale="Reds",
            ),
            use_container_width=True,
        )

with movements_tab:
    left, right = st.columns(2)
    with left:
        st.subheader("Top-10 Price Drops")
        st.dataframe(drops, use_container_width=True, hide_index=True)
    with right:
        st.subheader("Top-10 Price Growth")
        st.dataframe(growth, use_container_width=True, hide_index=True)

    st.subheader("Unstable Categories")
    if unstable_categories.empty:
        st.caption("At least two collection points are required for volatility analysis.")
    else:
        st.plotly_chart(
            px.bar(
                unstable_categories,
                x="category",
                y="avg_abs_change_percent",
                text="avg_abs_change_percent",
                color="max_abs_change_percent",
                color_continuous_scale="Oranges",
            ),
            use_container_width=True,
        )

with operations_tab:
    left, right = st.columns(2)

    with left:
        st.subheader("Collected Items By Day")
        if items_by_day.empty:
            st.caption("No collection runs yet.")
        else:
            st.plotly_chart(
                px.line(
                    items_by_day,
                    x="date",
                    y="items_collected",
                    color="source_name",
                    markers=True,
                ),
                use_container_width=True,
            )

    with right:
        st.subheader("Errors By Source")
        if collection_errors.empty:
            st.caption("No collection runs yet.")
        else:
            st.plotly_chart(
                px.bar(
                    collection_errors,
                    x="source_name",
                    y="errors_count",
                    text="errors_count",
                    color="failed_runs",
                    color_continuous_scale="Reds",
                ),
                use_container_width=True,
            )

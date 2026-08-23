import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

st.set_page_config(page_title="E-commerce Product Analytics", page_icon="📊", layout="wide")

@st.cache_data
def load():
    order_lines = pd.read_csv(DATA / "order_lines.csv", parse_dates=["order_date"])
    orders = pd.read_csv(DATA / "order_metrics.csv", parse_dates=["order_date"])
    customers = pd.read_csv(DATA / "customer_metrics.csv", parse_dates=["first_order","last_order"])
    products = pd.read_csv(DATA / "product_metrics.csv")
    categories = pd.read_csv(DATA / "category_metrics.csv")
    cohorts = pd.read_csv(DATA / "cohort_retention.csv")
    return order_lines, orders, customers, products, categories, cohorts

lines, orders, customers, products, categories, cohorts = load()

st.title("📊 E-commerce Product Analytics")
st.caption("Executive view: monetization · retention · product portfolio · customer value")

with st.sidebar:
    st.header("Filters")
    min_date = lines["order_date"].min().date()
    max_date = lines["order_date"].max().date()
    date_range = st.date_input(
        "Order period",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )
    all_categories = sorted(lines["category"].dropna().unique())
    selected_categories = st.multiselect("Category", all_categories, default=all_categories)

if len(date_range) != 2:
    st.warning("Select both start and end date.")
    st.stop()

start, end = date_range
f = lines[
    lines["order_date"].dt.date.between(start, end)
    & lines["category"].isin(selected_categories)
].copy()

order_f = (
    f.groupby(["order_id","customer_id","order_date"], as_index=False)
     .agg(revenue=("revenue","sum"), units=("quantity","sum"))
)
cust_orders = order_f.groupby("customer_id")["order_id"].nunique()

revenue = f["revenue"].sum()
n_orders = order_f["order_id"].nunique()
n_customers = order_f["customer_id"].nunique()
aov = revenue / n_orders if n_orders else 0
repeat_rate = (cust_orders >= 2).mean() if n_customers else 0

k1,k2,k3,k4,k5 = st.columns(5)
k1.metric("Revenue", f"{revenue:,.0f}")
k2.metric("Orders", f"{n_orders:,}")
k3.metric("Customers", f"{n_customers:,}")
k4.metric("AOV", f"{aov:,.0f}")
k5.metric("Repeat rate", f"{repeat_rate:.1%}")

st.divider()

left, right = st.columns(2)
with left:
    st.subheader("Revenue dynamics")
    trend = (
        order_f.assign(month=order_f["order_date"].dt.to_period("M").dt.to_timestamp())
        .groupby("month", as_index=False)
        .agg(revenue=("revenue","sum"))
    )
    st.line_chart(trend, x="month", y="revenue", use_container_width=True)

with right:
    st.subheader("Category contribution")
    cat = (
        f.groupby("category", as_index=False)
        .agg(revenue=("revenue","sum"))
        .sort_values("revenue", ascending=False)
    )
    st.bar_chart(cat, x="category", y="revenue", use_container_width=True)

st.subheader("Product portfolio")
review_cols = ["product_id","avg_rating","reviews"]
product_view = (
    f.groupby(["product_id","product_name","category"], as_index=False)
    .agg(revenue=("revenue","sum"), orders=("order_id","nunique"), units=("quantity","sum"))
    .merge(products[review_cols], on="product_id", how="left")
)
product_view["revenue_share"] = product_view["revenue"] / product_view["revenue"].sum()
st.dataframe(
    product_view.sort_values("revenue", ascending=False).head(15),
    use_container_width=True,
    hide_index=True,
    column_config={
        "revenue": st.column_config.NumberColumn(format="%.0f"),
        "revenue_share": st.column_config.NumberColumn(format="%.1%%"),
        "avg_rating": st.column_config.NumberColumn(format="%.2f"),
    },
)

c1, c2 = st.columns(2)
with c1:
    st.subheader("Rating × revenue")
    scatter = product_view.dropna(subset=["avg_rating"]).copy()
    st.scatter_chart(
        scatter,
        x="avg_rating",
        y="revenue",
        size="orders",
        use_container_width=True
    )

with c2:
    st.subheader("Customer value")
    customer_rank = (
        order_f.groupby("customer_id", as_index=False)
        .agg(
            orders=("order_id","nunique"),
            revenue=("revenue","sum")
        )
        .sort_values("revenue", ascending=False)
        .head(15)
    )
    st.bar_chart(customer_rank, x="customer_id", y="revenue", use_container_width=True)

st.subheader("Cohort retention")
co = cohorts.copy()
co["cohort_month"] = co["cohort_month"].astype(str)
pivot = co.pivot(index="cohort_month", columns="period", values="retention")
st.dataframe(
    (pivot * 100).round(1),
    use_container_width=True
)

st.divider()
st.subheader("Decision layer")
st.markdown("""
- **Monetization:** decompose revenue into order volume and AOV.
- **Retention:** monitor repeat purchase and cohort retention rather than revenue alone.
- **Portfolio:** investigate high-revenue / low-rating products as quality-risk candidates.
- **Growth:** test discoverability for high-rating / low-revenue products.
- **Experimentation:** use randomized tests for causal product decisions.
""")

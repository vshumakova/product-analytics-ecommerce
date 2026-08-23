from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

def load_raw():
    products = pd.read_csv(RAW / "products.csv")
    orders = pd.read_csv(RAW / "orders.csv", parse_dates=["order_date"])
    items = pd.read_csv(RAW / "order_items.csv")
    reviews = pd.read_csv(RAW / "reviews.csv", parse_dates=["created_at"])
    return products, orders, items, reviews

def build_order_lines(products, orders, items):
    lines = (
        items.merge(orders, on="order_id", how="inner", validate="many_to_one")
        .merge(
            products,
            on="product_id",
            how="inner",
            validate="many_to_one",
            suffixes=("_sale", "_catalog"),
        )
    )
    lines["revenue"] = lines["quantity"] * lines["price_sale"]
    return lines

def business_metrics(lines):
    order_level = (
        lines.groupby(["order_id", "customer_id"], as_index=False)
        .agg(revenue=("revenue", "sum"), units=("quantity", "sum"))
    )
    customers = order_level["customer_id"].nunique()
    orders = order_level["order_id"].nunique()
    revenue = order_level["revenue"].sum()
    customer_orders = order_level.groupby("customer_id")["order_id"].nunique()
    return {
        "revenue": float(revenue),
        "orders": int(orders),
        "customers": int(customers),
        "aov": float(revenue / orders) if orders else 0.0,
        "revenue_per_customer": float(revenue / customers) if customers else 0.0,
        "repeat_rate": float((customer_orders >= 2).mean()) if customers else 0.0,
    }

def cohort_retention(orders):
    x = orders[["customer_id", "order_id", "order_date"]].drop_duplicates().copy()
    x["order_date"] = pd.to_datetime(x["order_date"])
    x["order_month"] = x["order_date"].dt.to_period("M")
    first = x.groupby("customer_id")["order_month"].min().rename("cohort_month")
    x = x.join(first, on="customer_id")
    x["period"] = (x["order_month"] - x["cohort_month"]).apply(lambda z: z.n)
    out = (
        x.groupby(["cohort_month", "period"])["customer_id"]
        .nunique()
        .reset_index(name="active_customers")
    )
    out["cohort_size"] = out.groupby("cohort_month")["active_customers"].transform("first")
    out["retention"] = out["active_customers"] / out["cohort_size"]
    return out

def rfm_segments(order_metrics):
    x = order_metrics.copy()
    x["order_date"] = pd.to_datetime(x["order_date"])
    snapshot = x["order_date"].max() + pd.Timedelta(days=1)
    rfm = (
        x.groupby("customer_id")
        .agg(
            recency=("order_date", lambda s: (snapshot - s.max()).days),
            frequency=("order_id", "nunique"),
            monetary=("revenue", "sum"),
        )
    )
    rfm["r_score"] = 6 - pd.qcut(rfm["recency"].rank(method="first"), 5, labels=False) - 1
    rfm["f_score"] = pd.qcut(rfm["frequency"].rank(method="first"), 5, labels=False) + 1
    rfm["m_score"] = pd.qcut(rfm["monetary"].rank(method="first"), 5, labels=False) + 1
    rfm["segment"] = np.select(
        [
            (rfm.r_score >= 4) & (rfm.f_score >= 4),
            (rfm.r_score >= 4) & (rfm.m_score >= 4),
            (rfm.r_score <= 2),
        ],
        ["Champions", "High Value", "At Risk"],
        default="Core",
    )
    return rfm.reset_index()

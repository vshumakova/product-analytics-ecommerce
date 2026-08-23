from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

def run_checks():
    products = pd.read_csv(RAW / "products.csv")
    orders = pd.read_csv(RAW / "orders.csv")
    items = pd.read_csv(RAW / "order_items.csv")
    reviews = pd.read_csv(RAW / "reviews.csv")

    checks = {
        "product_id_unique": products["product_id"].is_unique,
        "order_id_unique": orders["order_id"].is_unique,
        "order_item_id_unique": items["order_item_id"].is_unique,
        "items_have_valid_orders": items["order_id"].isin(orders["order_id"]).all(),
        "items_have_valid_products": items["product_id"].isin(products["product_id"]).all(),
        "reviews_have_valid_products": reviews["product_id"].isin(products["product_id"]).all(),
        "positive_quantity": (items["quantity"] > 0).all(),
        "positive_item_price": (items["price"] > 0).all(),
        "ratings_in_range": reviews["rating"].between(1, 5).all(),
        "no_missing_order_dates": orders["order_date"].notna().all(),
    }
    failed = [k for k,v in checks.items() if not bool(v)]
    if failed:
        raise AssertionError(f"Data quality failed: {failed}")
    return checks

if __name__ == "__main__":
    print(run_checks())

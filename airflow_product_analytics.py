from datetime import datetime
from airflow import DAG
from airflow.operators.python import PythonOperator

def validate_data():
    from src.data_quality import run_checks
    run_checks()

def refresh_metrics():
    import pandas as pd
    from pathlib import Path
    from src.metrics import load_raw, build_order_lines, business_metrics

    root = Path(__file__).resolve().parent
    products, orders, items, reviews = load_raw()
    lines = build_order_lines(products, orders, items)
    pd.Series(business_metrics(lines)).to_csv(root / "reports" / "latest_kpis.csv")

with DAG(
    dag_id="ecommerce_product_analytics",
    start_date=datetime(2025, 1, 1),
    schedule="@daily",
    catchup=False,
    tags=["product-analytics", "ecommerce"],
) as dag:
    data_quality = PythonOperator(task_id="data_quality", python_callable=validate_data)
    metrics = PythonOperator(task_id="refresh_metrics", python_callable=refresh_metrics)

    data_quality >> metrics

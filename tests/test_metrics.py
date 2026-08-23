from src.metrics import load_raw, build_order_lines, business_metrics

def test_business_metrics_are_valid():
    products, orders, items, reviews = load_raw()
    lines = build_order_lines(products, orders, items)
    metrics = business_metrics(lines)
    assert metrics["orders"] == 1000
    assert metrics["customers"] > 0
    assert metrics["revenue"] > 0
    assert 0 <= metrics["repeat_rate"] <= 1

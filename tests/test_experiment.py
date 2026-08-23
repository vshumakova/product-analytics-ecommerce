from pathlib import Path
import pandas as pd
from src.experiment import conversion_test

def test_experiment_analysis():
    path = Path(__file__).resolve().parents[1] / "data" / "synthetic" / "ab_test_checkout.csv"
    df = pd.read_csv(path)
    result = conversion_test(df)
    assert 0 <= result["control_conversion"] <= 1
    assert 0 <= result["treatment_conversion"] <= 1
    assert 0 <= result["p_value"] <= 1

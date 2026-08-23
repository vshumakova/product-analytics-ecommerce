import numpy as np
import pandas as pd
from scipy import stats

def conversion_test(df):
    summary = df.groupby("variant").agg(
        users=("user_id","nunique"),
        conversions=("converted","sum")
    )
    summary["conversion_rate"] = summary["conversions"] / summary["users"]
    c = summary.loc["control"]
    t = summary.loc["treatment"]
    pooled = (c.conversions + t.conversions) / (c.users + t.users)
    se = np.sqrt(pooled*(1-pooled)*(1/c.users + 1/t.users))
    diff = t.conversion_rate - c.conversion_rate
    z = diff / se
    p = 2 * (1 - stats.norm.cdf(abs(z)))
    return {
        "control_conversion": float(c.conversion_rate),
        "treatment_conversion": float(t.conversion_rate),
        "absolute_uplift": float(diff),
        "relative_uplift": float(diff / c.conversion_rate),
        "p_value": float(p),
    }

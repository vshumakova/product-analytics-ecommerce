# 📊 E-commerce Product Analytics

**Portfolio project for Product Analyst / Product Analytics Intern**

![Executive dashboard](assets/executive_dashboard.png)

## Business problem

The project answers a product question rather than doing generic EDA:

> **How can an e-commerce product grow revenue without damaging repeat behavior and customer experience?**

The source dataset contains **orders, order items, products and reviews**. It supports monetization, retention and portfolio analysis, but it does **not** contain a product funnel or randomized experiment assignment.

---

## Executive findings

| Metric | Result |
|---|---:|
| Revenue | **23,804,796** |
| Orders | **1,000** |
| Purchasing customers | **149** |
| AOV | **23,805** |
| Revenue / customer | **159,764** |
| Repeat customer rate | **98.7%** |
| Orders / customer | **6.71** |
| Month-1 purchase retention | **43.6%** |

### 1. Electronics is the largest revenue category

**Электроника** contributes **34.0%** of total revenue, or **8,092,491**.

This makes the category commercially important, but traffic data is absent, so this should **not** be interpreted as evidence of superior category conversion.

### 2. Repeat behavior is exceptionally high

**98.7%** of customers make at least two purchases, with **6.71 orders/customer** on average.

The product implication is different from a typical low-retention marketplace: **repeat behavior is already an asset that should be protected while monetization is optimized**.

### 3. High revenue does not guarantee healthy customer feedback

The top-revenue product is **Function-based value-added hardware**, generating **1,215,763**.

Across products, rating and revenue correlation is only **0.29**. Several high-revenue items have weak ratings, creating a **quality / expectation risk**.

### 4. Customer revenue is not dominated by a tiny whale segment

The top 10% of customers account for about **19.3%** of revenue.

That suggests growth strategy should not focus only on a handful of extreme-value customers.

### 5. Cohort retention remains meaningful after the first purchase

Eligible-cohort purchase retention:

- M1: **43.6%**
- M2: **43.9%**
- M3: **40.5%**

This is transaction retention, not app/session retention.

> The dataset starts on **2024-09-03** and ends on **2025-09-01**. Edge calendar months are incomplete and are excluded from complete-month trend interpretation.

---

## Metric tree

```text
                         SUSTAINABLE REVENUE
                                  │
              ┌───────────────────┼───────────────────┐
              ↓                   ↓                   ↓
       Active Customers     Purchase Frequency       AOV
              │                   │                   │
        ┌─────┴─────┐             │             ┌─────┴─────┐
        ↓           ↓             ↓             ↓           ↓
      New       Returning    Orders / user   Units/order   Price
```

### Guardrails

- average rating;
- cancellations/refunds;
- complaint rate.

Only rating is available in the source data; missing guardrails are documented as instrumentation gaps.

---

## Product decisions

The full recommendation document is in:

**[`docs/BUSINESS_RECOMMENDATIONS.md`](docs/BUSINESS_RECOMMENDATIONS.md)**

Priority roadmap:

| Priority | Initiative | Primary metric | Guardrail |
|---|---|---|---|
| P0 | Diagnose high-revenue / low-rating products | repeat purchase | rating / returns |
| P1 | Promote high-rating / low-revenue products | revenue / eligible user | conversion |
| P1 | Personalize repeat-customer recommendations | revenue / customer | repeat rate |
| P2 | Instrument event funnel | event coverage | data quality |
| P2 | Run controlled experiments | conversion / ARPU | cancellation |

---

## Executive dashboard

Run:

```bash
streamlit run dashboard/app.py
```

Dashboard sections:

- revenue / orders / customers / AOV / repeat rate;
- monthly monetization;
- category contribution;
- product portfolio;
- rating × revenue diagnostic;
- customer value;
- cohort retention;
- decision layer.

---

## SQL portfolio

`sql/advanced_product_analytics.sql` includes:

- `ROW_NUMBER`
- `DENSE_RANK`
- `NTILE`
- `LAG`
- `FIRST_VALUE`
- `PERCENT_RANK`
- `CUME_DIST`
- cumulative `SUM() OVER`
- rolling / lifecycle calculations
- cohort retention
- customer purchase gaps
- Pareto contribution
- category benchmarks

This shows a reusable analytical layer, not only notebook code.

---

## A/B test

Notebook:

**`notebooks/ab_test_checkout.ipynb`**

Because the source data has no experiment assignment, the repository includes an explicitly labeled **synthetic experiment dataset**.

The notebook covers:

1. hypothesis;
2. primary / secondary / guardrail metrics;
3. sample-ratio-mismatch check;
4. conversion z-test;
5. confidence interval;
6. relative / absolute uplift;
7. ARPU bootstrap;
8. cancellation guardrail;
9. power / MDE;
10. ship / do-not-ship / inconclusive decision.

Synthetic demonstration result:

| Metric | Value |
|---|---:|
| Control CR | 11.33% |
| Treatment CR | 13.45% |
| Absolute uplift | 2.12% |
| Relative uplift | 18.7% |
| p-value | 0.0004 |
| 95% CI | [0.94%, 3.30%] |

**These are synthetic results, not source-business results.**

---

## Repository structure

```text
product-analytics-ecommerce-portfolio/
├── README.md
├── LICENSE
├── Makefile
├── requirements.txt
├── airflow_product_analytics.py
├── app.py
│
├── assets/
│   └── executive_dashboard.png
├── dashboard/
│   └── app.py
├── data/
│   ├── raw/
│   ├── processed/
│   └── synthetic/
├── docs/
│   └── BUSINESS_RECOMMENDATIONS.md
├── notebooks/
│   ├── executive_product_analysis.ipynb
│   └── ab_test_checkout.ipynb
├── reports/
│   └── executive_metrics.json
├── sql/
│   ├── core_metrics.sql
│   └── advanced_product_analytics.sql
├── src/
│   ├── metrics.py
│   ├── data_quality.py
│   └── experiment.py
├── tests/
└── .github/workflows/tests.yml
```

---

## Quick start

```bash
git clone <YOUR_GITHUB_REPOSITORY>
cd product-analytics-ecommerce-portfolio

python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate

pip install -r requirements.txt
pytest -q
streamlit run dashboard/app.py
```

---

## Data limitations

The transactional dataset does not contain:

- impressions;
- product-page views;
- add-to-cart events;
- checkout starts;
- traffic source;
- device;
- experiment assignment;
- refunds/cancellations.

Therefore this project does **not fabricate** funnel conversion or causal effects.

Recommended instrumentation:

```text
event_timestamp
user_id
session_id
event_name
product_id
category
source
device
experiment_id
variant
```

Product funnel after instrumentation:

```text
view_product → add_to_cart → begin_checkout → purchase
```

---

## Interview pitch

> I reframed a transactional e-commerce project around a Product Analytics problem: how to grow revenue without damaging repeat behavior and customer experience. I built a metric tree, validated source data, created monetization and cohort metrics, identified product portfolio risks and opportunities, and built an executive Streamlit dashboard. I also wrote advanced SQL with window functions and a complete A/B-test workflow including SRM, confidence intervals, power/MDE and guardrails. Where the source data cannot support a conclusion, I explicitly document the instrumentation gap instead of inventing funnel metrics.

---

**Stack:** Python · Pandas · NumPy · SciPy · Statsmodels · SQL · PostgreSQL · Streamlit · Jupyter · Airflow · pytest · GitHub Actions

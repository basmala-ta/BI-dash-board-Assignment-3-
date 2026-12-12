# Superstore Executive BI Dashboard

**Live app:** ADD-YOUR-STREAMLIT-URL-HERE

A Streamlit and Plotly dashboard over 8,399 retail order lines (Superstore Sales sample dataset, `data/superstore_sales.csv`).

## Features
- Filters for year, region, customer segment and product category, with an empty-state message
- 5 KPI cards with year-over-year changes
- Trend, comparison, relationship and drilldown charts
- Automated insight and filtered CSV download

## Run locally
```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## Screenshots
![Overview](screenshots/overview.png)
![Charts](screenshots/charts.png)

## Business recommendations
(Based on the full, unfiltered dataset.)
1. **Fix Tables and Bookcases.** They lose about $99K and $34K. Review price, discount and shipping cost, and drop products that stay unprofitable.
2. **Tighten discounts.** Margin is about 12% on discounts above 0% up to 5%, but about 8% from 5% to 10%. Require approval above 5% and test the effect, since this is a correlation.
3. **Promote high-margin lines.** Binders (30%), Envelopes (28%) and Labels (35%) earn well above average. Bundle and cross-sell them.

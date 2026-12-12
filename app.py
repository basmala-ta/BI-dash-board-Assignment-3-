from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Superstore Executive Dashboard", page_icon="📊", layout="wide")
DATA = Path(__file__).parent / "data" / "superstore_sales.csv"


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA, parse_dates=["Order Date"], date_format="%m/%d/%Y")
    df["Year"] = df["Order Date"].dt.year
    df["Month"] = df["Order Date"].dt.to_period("M").dt.to_timestamp()
    return df


df = load_data()

st.sidebar.header("Filters")


def pick(label, column):
    options = sorted(df[column].unique())
    return st.sidebar.multiselect(label, options, default=options)


years = pick("Year", "Year")
regions = pick("Region", "Region")
segments = pick("Customer segment", "Customer Segment")
categories = pick("Product category", "Product Category")

# Base keeps all years so the previous year is available for KPI deltas
base = df[df["Region"].isin(regions)
          & df["Customer Segment"].isin(segments)
          & df["Product Category"].isin(categories)]
view = base[base["Year"].isin(years)]

st.title("Superstore executive dashboard")
if view.empty:
    st.warning("No orders match these filters. Select at least one value in every filter.")
    st.stop()


def kpis(d):
    sales, profit = d["Sales"].sum(), d["Profit"].sum()
    orders = d["Order ID"].nunique()
    return {
        "Sales": sales,
        "Profit": profit,
        "Profit margin": profit / sales * 100 if sales else 0,
        "Orders": orders,
        "Avg order value": sales / orders if orders else 0,
    }


latest = max(years)
now, before = kpis(base[base["Year"] == latest]), kpis(base[base["Year"] == latest - 1])
has_prev = (base["Year"] == latest - 1).any()
total = kpis(view)

for col, (name, value) in zip(st.columns(5), total.items()):
    if name == "Profit margin":
        text = f"{value:.1f}%"
        delta = f"{now[name] - before[name]:+.1f} pts"
    else:
        text = f"{value:,.0f}" if name == "Orders" else f"${value:,.0f}"
        delta = f"{(now[name] - before[name]) / abs(before[name]) * 100:+.1f}%" if before[name] else None
    col.metric(name, text, delta if has_prev else None)
st.caption(f"Values cover the selected years. Arrows compare {latest} with {latest - 1}. Amounts are in the dataset's currency.")

by_sub = view.groupby("Product Sub-Category", as_index=False)[["Sales", "Profit"]].sum()
best = by_sub.loc[by_sub["Profit"].idxmax()]
worst = by_sub.loc[by_sub["Profit"].idxmin()]
note = (f"**Insight:** {best['Product Sub-Category']} earns the most profit (${best['Profit']:,.0f}). "
        f"{worst['Product Sub-Category']} is the weakest (${worst['Profit']:,.0f}).")
if worst["Profit"] < 0:
    note += " Review its pricing, discounts and shipping cost."
st.info(note.replace("$", "\\$"))

left, right = st.columns(2)

trend = view.groupby("Month", as_index=False)[["Sales", "Profit"]].sum()
left.subheader("Monthly trend")
left.plotly_chart(px.line(trend, x="Month", y=["Sales", "Profit"], markers=True), width="stretch")

right.subheader("Profit by sub-category")
right.plotly_chart(px.bar(by_sub.sort_values("Profit"), x="Profit", y="Product Sub-Category",
                          orientation="h"), width="stretch")

left.subheader("Discount vs. profit")
left.plotly_chart(px.scatter(view, x="Discount", y="Profit", color="Product Category",
                             hover_data=["Product Name", "Sales"], opacity=0.6), width="stretch")

right.subheader("Sales drilldown (click a box)")
tree = px.treemap(view, path=["Region", "Product Category", "Product Sub-Category"], values="Sales")
right.plotly_chart(tree, width="stretch")

st.download_button("Download filtered CSV", view.drop(columns=["Month"]).to_csv(index=False),
                   "filtered_sales.csv", "text/csv")

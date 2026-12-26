"""Streamlit sales dashboard.

Usage:
    pip install streamlit pandas numpy
    streamlit run app.py
"""
from pathlib import Path

import streamlit as st

from metrics import filter_orders, kpis, load_orders, monthly_revenue, revenue_share, top_products

st.set_page_config(page_title="Sales dashboard", layout="wide")
orders = load_orders(Path(__file__).parent / "data" / "orders.csv")

st.sidebar.header("Filters")
cities = st.sidebar.multiselect("City", sorted(orders["city"].unique()))
categories = st.sidebar.multiselect("Category", sorted(orders["category"].unique()))
start, end = st.sidebar.date_input(
    "Date range", (orders["order_date"].min().date(), orders["order_date"].max().date())
)
view = filter_orders(orders, cities, categories, start, end)

st.title("Sales dashboard")
if view.empty:
    st.info("No orders match these filters.")
    st.stop()

k = kpis(view)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Revenue", f"৳{k['revenue']:,.0f}")
c2.metric("Orders", f"{k['orders']:,}")
c3.metric("Units sold", f"{k['units']:,}")
c4.metric("Average order", f"৳{k['avg_order_value']:,.0f}")

st.subheader("Revenue by month")
st.line_chart(monthly_revenue(view), x="month", y="revenue")

left, right = st.columns(2)
with left:
    st.subheader("Top 5 products")
    st.dataframe(top_products(view), hide_index=True, use_container_width=True)
with right:
    st.subheader("Revenue by city")
    st.bar_chart(revenue_share(view, "city"), x="city", y="revenue")

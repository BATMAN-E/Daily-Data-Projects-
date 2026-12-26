"""All the numbers behind the dashboard, kept separate from the UI so they can be tested."""
from __future__ import annotations

from pathlib import Path

import pandas as pd


def load_orders(path: Path | str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["order_date"])
    df["revenue"] = df["quantity"] * df["unit_price"]
    df["month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()
    return df


def filter_orders(df: pd.DataFrame, cities=None, categories=None, start=None, end=None) -> pd.DataFrame:
    mask = pd.Series(True, index=df.index)
    if cities:
        mask &= df["city"].isin(cities)
    if categories:
        mask &= df["category"].isin(categories)
    if start is not None:
        mask &= df["order_date"] >= pd.Timestamp(start)
    if end is not None:
        mask &= df["order_date"] <= pd.Timestamp(end)
    return df[mask]


def kpis(df: pd.DataFrame) -> dict:
    orders = int(df["order_id"].nunique())
    revenue = float(df["revenue"].sum())
    return {
        "revenue": revenue,
        "orders": orders,
        "units": int(df["quantity"].sum()),
        "avg_order_value": round(revenue / orders, 2) if orders else 0.0,
    }


def monthly_revenue(df: pd.DataFrame) -> pd.DataFrame:
    monthly = df.groupby("month", as_index=False)["revenue"].sum()
    monthly["change_pct"] = (monthly["revenue"].pct_change() * 100).round(1)
    return monthly


def top_products(df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    return (
        df.groupby(["product", "category"], as_index=False)
        .agg(revenue=("revenue", "sum"), units=("quantity", "sum"))
        .sort_values("revenue", ascending=False)
        .head(n)
        .reset_index(drop=True)
    )


def revenue_share(df: pd.DataFrame, by: str) -> pd.DataFrame:
    share = df.groupby(by, as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
    share["share_pct"] = (share["revenue"] / share["revenue"].sum() * 100).round(1)
    return share.reset_index(drop=True)

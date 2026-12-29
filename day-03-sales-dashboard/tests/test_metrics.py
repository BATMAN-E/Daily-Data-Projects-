from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from metrics import filter_orders, kpis, load_orders, monthly_revenue, revenue_share, top_products  # noqa: E402

DATA = Path(__file__).resolve().parents[1] / "data" / "orders.csv"


def test_kpis_add_up():
    df = load_orders(DATA)
    k = kpis(df)
    assert k["orders"] == len(df)
    assert k["revenue"] == (df["quantity"] * df["unit_price"]).sum()
    assert k["avg_order_value"] == round(k["revenue"] / k["orders"], 2)


def test_filters():
    df = load_orders(DATA)
    view = filter_orders(df, cities=["Dhaka"], categories=["Electronics"], start="2026-03-01", end="2026-03-31")
    assert set(view["city"]) == {"Dhaka"}
    assert set(view["category"]) == {"Electronics"}
    assert view["order_date"].dt.month.eq(3).all()


def test_monthly_has_twelve_months():
    monthly = monthly_revenue(load_orders(DATA))
    assert len(monthly) == 12
    assert monthly["revenue"].sum() == load_orders(DATA)["revenue"].sum()


def test_top_products_sorted():
    top = top_products(load_orders(DATA))
    assert len(top) == 5
    assert top["revenue"].is_monotonic_decreasing


def test_shares_sum_to_100():
    share = revenue_share(load_orders(DATA), "city")
    assert abs(share["share_pct"].sum() - 100) < 0.5

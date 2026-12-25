"""Create a year of made-up store orders for the dashboard.

Usage:
    python make_sample_data.py   # writes data/orders.csv
"""
from pathlib import Path

import numpy as np
import pandas as pd

RNG = np.random.default_rng(7)
PRODUCTS = {  # product: (category, unit price in BDT)
    "Notebook": ("Stationery", 120),
    "Pen pack": ("Stationery", 150),
    "Backpack": ("Bags", 1800),
    "Water bottle": ("Accessories", 450),
    "Desk lamp": ("Electronics", 1250),
    "Earphones": ("Electronics", 950),
    "Calculator": ("Electronics", 700),
}
CITIES = ["Chattogram", "Dhaka", "Sylhet", "Khulna", "Rajshahi"]


def make_orders(n: int = 1500) -> pd.DataFrame:
    days = pd.date_range("2026-01-01", "2026-12-31", freq="D")
    # More orders before the school year starts (January) and before Eid sales (March).
    weights = np.ones(len(days))
    weights[(days.month == 1) | (days.month == 3)] = 1.8
    weights /= weights.sum()
    dates = RNG.choice(days, size=n, p=weights)
    names = list(PRODUCTS)
    product = RNG.choice(names, size=n, p=[0.25, 0.2, 0.08, 0.15, 0.1, 0.12, 0.1])
    df = pd.DataFrame(
        {
            "order_id": np.arange(10001, 10001 + n),
            "order_date": pd.to_datetime(dates),
            "city": RNG.choice(CITIES, size=n, p=[0.3, 0.35, 0.12, 0.12, 0.11]),
            "product": product,
            "category": [PRODUCTS[p][0] for p in product],
            "quantity": RNG.integers(1, 5, size=n),
            "unit_price": [PRODUCTS[p][1] for p in product],
        }
    )
    return df.sort_values("order_date").reset_index(drop=True)


if __name__ == "__main__":
    out = Path(__file__).parent / "data" / "orders.csv"
    out.parent.mkdir(exist_ok=True)
    make_orders().to_csv(out, index=False)
    print(f"Saved {out}")

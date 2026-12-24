from pathlib import Path
import sys

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cleaner import clean, parse_date, parse_money  # noqa: E402

DATA = Path(__file__).resolve().parents[1] / "data" / "messy_sales.csv"


def load():
    return clean(pd.read_csv(DATA, dtype=str))


def test_money():
    assert parse_money("৳1,050") == 1050.0
    assert parse_money("n/a") is None


def test_dates():
    assert parse_date("02/11/2026") == pd.Timestamp("2026-11-02")
    assert parse_date("2026/11/04") == pd.Timestamp("2026-11-04")
    assert parse_date("Nov 3 2026") == pd.Timestamp("2026-11-03")
    assert parse_date("not a date") is None


def test_rows_and_duplicates():
    df, report = load()
    assert report.rows_in == 10
    assert len(df) == 8
    assert df["order_id"].is_unique


def test_cities_and_names():
    df, _ = load()
    assert set(df["city"]) == {"Chattogram", "Dhaka", "Sylhet", "Khulna"}
    assert "Rahim Uddin" in set(df["customer_name"])
    assert "Unknown" in set(df["customer_name"])


def test_negative_qty_flagged():
    df, _ = load()
    assert df.loc[df["order_id"] == 1007, "qty"].isna().all()

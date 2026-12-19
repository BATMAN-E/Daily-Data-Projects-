"""Messy CSV cleaner.

Reads a messy CSV, fixes the common problems step by step, and writes a clean
CSV plus a short report of what changed.

Usage:
    python cleaner.py data/messy_sales.csv -o output/clean_sales.csv
"""
from __future__ import annotations

import argparse
import re
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

# Different spellings of the same city, mapped to one name.
CITY_ALIASES = {
    "chittagong": "Chattogram",
    "ctg": "Chattogram",
    "chattogram": "Chattogram",
    "dhaka": "Dhaka",
    "sylhet": "Sylhet",
    "khulna": "Khulna",
}

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[a-z]{2,}$")


@dataclass
class Report:
    rows_in: int = 0
    rows_out: int = 0
    notes: list[str] = field(default_factory=list)

    def add(self, note: str) -> None:
        self.notes.append(note)

    def __str__(self) -> str:
        lines = [f"Rows in: {self.rows_in}", f"Rows out: {self.rows_out}", ""]
        lines += [f"- {n}" for n in self.notes]
        return "\n".join(lines)


def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """'Order ID ' -> 'order_id'."""
    df.columns = (
        df.columns.str.strip().str.lower().str.replace(r"[^a-z0-9]+", "_", regex=True).str.strip("_")
    )
    return df


def parse_money(value) -> float | None:
    """'৳1,050' -> 1050.0, 'n/a' -> None."""
    if pd.isna(value):
        return None
    text = re.sub(r"[^0-9.\-]", "", str(value))
    try:
        return float(text) if text else None
    except ValueError:
        return None


def parse_date(value) -> pd.Timestamp | None:
    """Accepts 2026-11-02, 2026/11/04, 02/11/2026, 05-11-2026 and 'Nov 3 2026'.

    Day-first is used for 02/11/2026 style dates, as is usual in Bangladesh.
    """
    if pd.isna(value):
        return None
    text = str(value).strip()
    if re.match(r"^\d{4}[-/]\d{1,2}[-/]\d{1,2}$", text):
        result = pd.to_datetime(text.replace("/", "-"), format="%Y-%m-%d", errors="coerce")
    else:
        result = pd.to_datetime(text, dayfirst=True, errors="coerce")
    return None if pd.isna(result) else result


def clean(df: pd.DataFrame) -> tuple[pd.DataFrame, Report]:
    report = Report(rows_in=len(df))
    df = clean_column_names(df.copy())

    # 1. Drop rows that are completely empty.
    before = len(df)
    df = df.dropna(how="all")
    if before - len(df):
        report.add(f"Removed {before - len(df)} empty row(s).")

    # 2. Trim spaces in every text column.
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].astype("string").str.strip()

    # 3. Remove exact duplicate rows.
    before = len(df)
    df = df.drop_duplicates()
    if before - len(df):
        report.add(f"Removed {before - len(df)} duplicate row(s).")

    # 4. Names in Title Case, missing names flagged.
    df["customer_name"] = df["customer_name"].str.title()
    missing = int(df["customer_name"].isna().sum())
    if missing:
        df["customer_name"] = df["customer_name"].fillna("Unknown")
        report.add(f"Filled {missing} missing customer name(s) with 'Unknown'.")

    # 5. One spelling per city.
    df["city"] = df["city"].str.lower().map(lambda c: CITY_ALIASES.get(c, c.title() if isinstance(c, str) else c))

    # 6. Dates in one format.
    df["order_date"] = df["order_date"].map(parse_date)
    bad_dates = int(df["order_date"].isna().sum())
    if bad_dates:
        report.add(f"{bad_dates} date(s) could not be read and were left empty.")

    # 7. Numbers: prices without currency signs, quantities as whole numbers.
    df["unit_price"] = df["unit_price"].map(parse_money)
    df["qty"] = pd.to_numeric(df["qty"], errors="coerce")
    negative = int((df["qty"] < 0).sum())
    if negative:
        df.loc[df["qty"] < 0, "qty"] = pd.NA
        report.add(f"{negative} negative quantity value(s) set to empty for review.")
    df["qty"] = df["qty"].astype("Int64")
    df["order_id"] = pd.to_numeric(df["order_id"], errors="coerce").astype("Int64")

    # 8. Emails lower case, invalid ones flagged.
    df["email"] = df["email"].str.lower()
    df["email_valid"] = df["email"].fillna("").str.match(EMAIL_RE)

    # 9. A total column, only where both numbers are known.
    df["total"] = df["qty"].astype("Float64") * df["unit_price"].astype("Float64")

    report.add(f"{int((~df['email_valid']).sum())} row(s) have a missing or invalid email.")
    report.rows_out = len(df)
    return df.reset_index(drop=True), report


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean a messy sales CSV.")
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path, default=Path("output/clean_sales.csv"))
    args = parser.parse_args()

    raw = pd.read_csv(args.input, dtype=str, skipinitialspace=False)
    cleaned, report = clean(raw)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(args.output, index=False, date_format="%Y-%m-%d")
    report_path = args.output.with_name(args.output.stem + "_report.txt")
    report_path.write_text(str(report) + "\n", encoding="utf-8")

    print(report)
    print(f"\nSaved {args.output} and {report_path}")


if __name__ == "__main__":
    main()

# Day 1: Messy CSV cleaner

Real-world data is rarely clean. This script takes a messy sales export and fixes the problems I run into most often, then writes a clean CSV and a short report of every change.

## What it fixes

| Problem in the raw file | What the cleaner does |
| --- | --- |
| Column names like `Order ID ` | Renames to `order_id` |
| Empty rows and exact duplicates | Removes them |
| Extra spaces, `rahim uddin`, `MIM AKTER` | Trims and uses Title Case |
| `Chittagong`, `CTG`, `chattogram` | One city name: `Chattogram` |
| Five different date formats | One format: `YYYY-MM-DD` (day-first for `02/11/2026`) |
| Prices like `৳120` or `1,050` | Plain numbers |
| Negative or missing quantities | Left empty and counted in the report |
| Invalid emails | Lower case, plus an `email_valid` column |

It also adds a `total` column (quantity × unit price).

## Run it

```bash
pip install pandas
python cleaner.py data/messy_sales.csv -o output/clean_sales.csv
```

Tests:

```bash
pip install pytest
pytest -q
```

## Example report

```
Rows in: 10
Rows out: 8

- Removed 1 empty row(s).
- Removed 1 duplicate row(s).
- Filled 1 missing customer name(s) with 'Unknown'.
- 1 date(s) could not be read and were left empty.
- 1 negative quantity value(s) set to empty for review.
- 2 row(s) have a missing or invalid email.
```

## What I learned

- Read every column as text first (`dtype=str`), then convert on purpose. Letting pandas guess hides problems.
- Never silently fix a value you can't be sure about. Flag it and report it.
- Small cleaning rules add up: this is the core idea behind my messy data cleaning app.

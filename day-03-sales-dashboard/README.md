# Day 3: Sales dashboard

An interactive sales dashboard built with Streamlit. Pick a city, a product category and a date range, and the dashboard updates its key numbers, monthly revenue trend, top products and revenue by city.

The data in `data/orders.csv` is a year of made-up store orders (1,500 orders, prices in BDT), created by `make_sample_data.py`.

## What it shows

- **Key numbers:** revenue, orders, units sold and average order value
- **Revenue by month:** a line chart, with the month-on-month change in `metrics.py`
- **Top 5 products:** by revenue, with units sold
- **Revenue by city:** a bar chart and each city's share

## How it's built

- `metrics.py` holds every calculation as plain pandas functions, so they can be tested without opening the app.
- `app.py` is only the Streamlit layout: filters in the sidebar, then the numbers and charts.

## Run it

```bash
pip install streamlit pandas numpy
streamlit run app.py
```

Tests (no Streamlit needed):

```bash
pip install pytest
pytest -q
```

## What the sample data shows

- Revenue was about ৳2.25 million from 1,500 orders, about ৳1,500 per order.
- January and March are the busiest months, before the school year and the Eid sales.
- Backpacks earn the most revenue even though they sell fewer units, because each one costs more.
- Dhaka and Chattogram together bring in about two thirds of revenue.

## What I learned

- Keep the numbers apart from the screen. Testing `metrics.py` is easy; testing a dashboard by clicking is not.
- Average order value and units tell different stories from revenue alone.
- A good filter sidebar turns one chart into dozens of answers.

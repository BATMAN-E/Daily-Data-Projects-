# Day 2: Instagram engagement analysis

Which posts actually work? This project takes an Instagram post export and answers three questions: which post type works best, which time of day works best, and which topics stand out.

The data in `data/instagram_posts.csv` is made-up sample data (90 posts), created by `make_sample_data.py`, so no real account numbers are shared. Swap in your own export with the same columns to analyse a real account.

## Columns

`post_id, posted_at, post_type, topic, reach, likes, comments, saves, shares`

## Metrics

- **Engagement rate:** (likes + comments + saves + shares) ÷ reach × 100
- **Save rate:** saves ÷ reach × 100. Saves show that people found a post worth keeping.

## Run it

```bash
pip install pandas numpy
python analyze.py data/instagram_posts.csv
python analyze.py data/instagram_posts.csv --charts   # needs matplotlib, saves charts to output/
```

Tests:

```bash
pip install pytest
pytest -q
```

## What the sample data shows

- Reels reach the most people: about 1,590 on average, twice as many as single images.
- Carousels get saved the most (3.2 saves per 100 views), so they suit tips people want to keep.
- Evening posts reach the most people.
- Data cleaning is the strongest topic by engagement rate.

## What I learned

- Reach and engagement rate tell different stories. Reels win on reach, carousels win on engagement.
- Divide by reach, not followers, to compare posts fairly.
- Keep a real account's numbers out of a public repo by building realistic sample data instead.

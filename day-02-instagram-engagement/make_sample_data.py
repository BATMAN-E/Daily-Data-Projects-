"""Create a sample Instagram export so the analysis can run without real account data.

The numbers are made up, with patterns built in on purpose (reels reach more people,
carousels get more saves, evening posts do better) so the analysis has something to find.

Usage:
    python make_sample_data.py   # writes data/instagram_posts.csv
"""
from pathlib import Path

import numpy as np
import pandas as pd

RNG = np.random.default_rng(42)
TYPES = {"Reel": 1.6, "Carousel": 1.1, "Image": 0.8}  # reach multiplier
TOPICS = ["Excel tips", "Power BI", "Data cleaning", "Marketing", "Behind the scenes"]


def make_posts(n: int = 90) -> pd.DataFrame:
    start = pd.Timestamp("2026-09-01")
    rows = []
    for i in range(n):
        post_type = RNG.choice(list(TYPES), p=[0.35, 0.40, 0.25])
        hour = int(RNG.choice([8, 10, 13, 16, 19, 21]))
        day = start + pd.Timedelta(days=int(i * 1.0) + int(RNG.integers(0, 2)))
        evening = 1.3 if hour >= 19 else 1.0
        reach = int(RNG.normal(900, 200) * TYPES[post_type] * evening)
        reach = max(reach, 150)
        likes = int(reach * RNG.uniform(0.04, 0.08))
        comments = int(reach * RNG.uniform(0.002, 0.01))
        saves = int(reach * RNG.uniform(0.01, 0.02) * (2.2 if post_type == "Carousel" else 1))
        shares = int(reach * RNG.uniform(0.003, 0.012))
        rows.append(
            {
                "post_id": f"P{i + 1:03d}",
                "posted_at": day.replace(hour=hour),
                "post_type": post_type,
                "topic": RNG.choice(TOPICS),
                "reach": reach,
                "likes": likes,
                "comments": comments,
                "saves": saves,
                "shares": shares,
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    out = Path(__file__).parent / "data" / "instagram_posts.csv"
    out.parent.mkdir(exist_ok=True)
    make_posts().to_csv(out, index=False)
    print(f"Saved {out}")

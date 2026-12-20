from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analyze import insights, load, report, summarize  # noqa: E402

DATA = Path(__file__).resolve().parents[1] / "data" / "instagram_posts.csv"


def test_engagement_rate_math():
    df = load(DATA)
    row = df.iloc[0]
    expected = round((row.likes + row.comments + row.saves + row.shares) / row.reach * 100, 2)
    assert row.engagement_rate == expected


def test_summary_counts_every_post():
    df = load(DATA)
    assert summarize(df, "post_type")["posts"].sum() == len(df)
    assert summarize(df, "time_slot")["posts"].sum() == len(df)


def test_built_in_patterns_are_found():
    df = load(DATA)
    by_type = summarize(df, "post_type")
    assert by_type["avg_reach"].idxmax() == "Reel"
    assert by_type["avg_save_rate"].idxmax() == "Carousel"
    assert summarize(df, "time_slot")["avg_reach"].idxmax() == "Evening"


def test_report_has_insights():
    df = load(DATA)
    text = report(df)
    assert "What this means" in text
    assert len(insights(df)) == 4

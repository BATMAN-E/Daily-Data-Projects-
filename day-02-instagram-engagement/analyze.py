"""Instagram engagement analysis.

Answers three questions from a post export:
1. Which post type works best?
2. Which time of day and day of week work best?
3. Which topics and posts stand out?

Usage:
    python analyze.py data/instagram_posts.csv            # prints the report
    python analyze.py data/instagram_posts.csv --charts   # also saves charts (needs matplotlib)
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

ACTIONS = ["likes", "comments", "saves", "shares"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def load(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["posted_at"])
    df["interactions"] = df[ACTIONS].sum(axis=1)
    # Engagement rate by reach: interactions per 100 people who saw the post.
    df["engagement_rate"] = (df["interactions"] / df["reach"] * 100).round(2)
    df["save_rate"] = (df["saves"] / df["reach"] * 100).round(2)
    df["hour"] = df["posted_at"].dt.hour
    df["weekday"] = pd.Categorical(df["posted_at"].dt.day_name(), categories=DAYS, ordered=True)
    df["time_slot"] = pd.cut(
        df["hour"], bins=[0, 11, 16, 24], right=False, labels=["Morning", "Afternoon", "Evening"]
    )
    return df


def summarize(df: pd.DataFrame, by: str) -> pd.DataFrame:
    return (
        df.groupby(by, observed=True)
        .agg(
            posts=("post_id", "count"),
            avg_reach=("reach", "mean"),
            avg_engagement_rate=("engagement_rate", "mean"),
            avg_save_rate=("save_rate", "mean"),
        )
        .round(1)
        .sort_values("avg_engagement_rate", ascending=False)
    )


def insights(df: pd.DataFrame) -> list[str]:
    by_type = summarize(df, "post_type")
    by_slot = summarize(df, "time_slot")
    by_topic = summarize(df, "topic")
    reach_leader = by_type["avg_reach"].idxmax()
    save_leader = by_type["avg_save_rate"].idxmax()
    best_slot = by_slot["avg_reach"].idxmax()
    best_topic = by_topic.index[0]
    return [
        f"{reach_leader}s reach the most people: {by_type.loc[reach_leader, 'avg_reach']:.0f} on average.",
        f"{save_leader}s get saved the most ({by_type.loc[save_leader, 'avg_save_rate']:.1f} saves per 100 views), "
        "so they work best for tips people want to keep.",
        f"{best_slot} posts reach the most people ({by_slot.loc[best_slot, 'avg_reach']:.0f} on average).",
        f"'{best_topic}' has the highest engagement rate of any topic.",
    ]


def report(df: pd.DataFrame) -> str:
    parts = [
        f"Posts analysed: {len(df)} ({df['posted_at'].min():%b %d} to {df['posted_at'].max():%b %d, %Y})",
        f"Average reach: {df['reach'].mean():.0f} | Average engagement rate: {df['engagement_rate'].mean():.1f}%",
        "",
        "By post type",
        summarize(df, "post_type").to_string(),
        "",
        "By time of day",
        summarize(df, "time_slot").to_string(),
        "",
        "By day of week",
        summarize(df, "weekday").to_string(),
        "",
        "By topic",
        summarize(df, "topic").to_string(),
        "",
        "Top 5 posts by engagement rate",
        df.nlargest(5, "engagement_rate")[["post_id", "post_type", "topic", "reach", "engagement_rate"]].to_string(
            index=False
        ),
        "",
        "What this means",
    ]
    parts += [f"- {line}" for line in insights(df)]
    return "\n".join(parts)


def save_charts(df: pd.DataFrame, folder: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    folder.mkdir(parents=True, exist_ok=True)
    for column, title, name in [
        ("post_type", "Average reach by post type", "reach_by_type.png"),
        ("time_slot", "Average reach by time of day", "reach_by_time.png"),
    ]:
        data = summarize(df, column)["avg_reach"].sort_values()
        ax = data.plot(kind="barh", color="#4C72B0", figsize=(7, 3.5))
        ax.set_title(title)
        ax.set_xlabel("Average reach")
        ax.set_ylabel("")
        plt.tight_layout()
        plt.savefig(folder / name, dpi=150)
        plt.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyse Instagram post engagement.")
    parser.add_argument("input", type=Path)
    parser.add_argument("--charts", action="store_true", help="save charts to output/ (needs matplotlib)")
    args = parser.parse_args()

    df = load(args.input)
    print(report(df))
    if args.charts:
        save_charts(df, Path("output"))
        print("\nCharts saved in output/")


if __name__ == "__main__":
    main()

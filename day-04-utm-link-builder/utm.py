"""UTM link builder and campaign link log.

UTM tags tell analytics tools (like Google Analytics) where a visitor came from.
This tool builds clean, consistent tagged links and keeps a log of every link you make.

Usage:
    python utm.py build https://example.com/pricing --source instagram --medium social --campaign new_year_sale
    python utm.py build https://example.com --source newsletter --medium email --campaign jan_update --content top_button
    python utm.py batch data/campaign_plan.csv          # build many links from a CSV
    python utm.py summary                               # count links by source and campaign
"""
from __future__ import annotations

import argparse
import csv
import re
from datetime import date
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

LOG = Path(__file__).parent / "output" / "utm_log.csv"
LOG_FIELDS = ["created", "url", "source", "medium", "campaign", "content", "term", "tagged_url"]
REQUIRED = ("source", "medium", "campaign")


def clean_value(value: str) -> str:
    """'New Year Sale!' -> 'new_year_sale'. Keeps tags consistent so reports don't split."""
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "_", value)
    return value.strip("_")


def build_link(url: str, source: str, medium: str, campaign: str, content: str = "", term: str = "") -> str:
    parts = urlsplit(url.strip())
    if parts.scheme not in ("http", "https") or not parts.netloc:
        raise ValueError(f"Not a full web address: {url!r}")
    tags = {"source": source, "medium": medium, "campaign": campaign, "content": content, "term": term}
    for name in REQUIRED:
        if not clean_value(tags[name]):
            raise ValueError(f"utm_{name} is required")
    # Keep the page's own query values, drop any old UTM tags, then add the new ones.
    query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True) if not k.startswith("utm_")]
    query += [(f"utm_{k}", clean_value(v)) for k, v in tags.items() if clean_value(v)]
    return urlunsplit((parts.scheme, parts.netloc, parts.path or "/", urlencode(query), parts.fragment))


def log_link(row: dict, log_path: Path = LOG) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    new_file = not log_path.exists()
    with log_path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=LOG_FIELDS)
        if new_file:
            writer.writeheader()
        writer.writerow({k: row.get(k, "") for k in LOG_FIELDS})


def build_and_log(url, source, medium, campaign, content="", term="", log_path: Path = LOG) -> str:
    tagged = build_link(url, source, medium, campaign, content, term)
    log_link(
        {
            "created": date.today().isoformat(),
            "url": url,
            "source": clean_value(source),
            "medium": clean_value(medium),
            "campaign": clean_value(campaign),
            "content": clean_value(content),
            "term": clean_value(term),
            "tagged_url": tagged,
        },
        log_path,
    )
    return tagged


def batch(plan_path: Path, log_path: Path = LOG) -> list[str]:
    with plan_path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return [
        build_and_log(r["url"], r["source"], r["medium"], r["campaign"], r.get("content", ""), r.get("term", ""), log_path)
        for r in rows
    ]


def summary(log_path: Path = LOG) -> dict:
    counts: dict[str, dict[str, int]] = {"source": {}, "campaign": {}}
    if not log_path.exists():
        return counts
    with log_path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            for key in counts:
                counts[key][row[key]] = counts[key].get(row[key], 0) + 1
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(description="Build UTM-tagged campaign links.")
    sub = parser.add_subparsers(dest="command", required=True)
    b = sub.add_parser("build", help="build one link")
    b.add_argument("url")
    for name in ("source", "medium", "campaign"):
        b.add_argument(f"--{name}", required=True)
    b.add_argument("--content", default="")
    b.add_argument("--term", default="")
    p = sub.add_parser("batch", help="build links from a CSV with url,source,medium,campaign,content,term")
    p.add_argument("plan", type=Path)
    sub.add_parser("summary", help="count logged links by source and campaign")
    args = parser.parse_args()

    if args.command == "build":
        print(build_and_log(args.url, args.source, args.medium, args.campaign, args.content, args.term))
    elif args.command == "batch":
        for link in batch(args.plan):
            print(link)
        print(f"\nLogged in {LOG}")
    else:
        for key, values in summary().items():
            print(f"By {key}:")
            for name, n in sorted(values.items(), key=lambda x: -x[1]):
                print(f"  {name}: {n}")


if __name__ == "__main__":
    main()

from pathlib import Path
from urllib.parse import parse_qs, urlsplit
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from utm import batch, build_link, clean_value, summary  # noqa: E402

PLAN = Path(__file__).resolve().parents[1] / "data" / "campaign_plan.csv"


def query(url):
    return {k: v[0] for k, v in parse_qs(urlsplit(url).query).items()}


def test_clean_value():
    assert clean_value("  New Year Sale! ") == "new_year_sale"
    assert clean_value("Instagram") == "instagram"


def test_build_link_adds_tags():
    q = query(build_link("https://example.com/pricing", "Instagram", "Social", "New Year Sale"))
    assert q == {"utm_source": "instagram", "utm_medium": "social", "utm_campaign": "new_year_sale"}


def test_keeps_page_query_and_replaces_old_utm():
    url = "https://example.com/blog?ref=home&utm_source=old"
    q = query(build_link(url, "linkedin", "social", "tips"))
    assert q["ref"] == "home"
    assert q["utm_source"] == "linkedin"


def test_rejects_bad_input():
    with pytest.raises(ValueError):
        build_link("example.com", "a", "b", "c")
    with pytest.raises(ValueError):
        build_link("https://example.com", "a", "", "c")


def test_batch_and_summary(tmp_path):
    log = tmp_path / "log.csv"
    links = batch(PLAN, log)
    assert len(links) == 7
    counts = summary(log)
    assert counts["source"]["instagram"] == 2
    assert counts["campaign"]["new_year_sale"] == 3

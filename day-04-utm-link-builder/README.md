# Day 4: UTM link builder

When you share a link in a post, an email or an ad, UTM tags tell your analytics tool where each visitor came from. Typing them by hand leads to messy reports, because "Instagram", "instagram" and "IG" show up as three different sources.

This command-line tool builds clean, consistent UTM links, builds many at once from a campaign plan, and keeps a log of every link you make.

## What it does

- Turns any label into a clean tag: `New Year Sale!` becomes `new_year_sale`
- Requires source, medium and campaign, so no link goes out half-tagged
- Keeps the page's own query values and replaces any old UTM tags
- Logs every link to `output/utm_log.csv` and counts them by source and campaign

## Run it

No packages needed, only Python 3.

```bash
python utm.py build https://example.com/pricing --source instagram --medium social --campaign "New Year Sale"
python utm.py batch data/campaign_plan.csv
python utm.py summary
```

Example output:

```
https://example.com/pricing?utm_source=instagram&utm_medium=social&utm_campaign=new_year_sale
```

Tests:

```bash
pip install pytest
pytest -q
```

## The five UTM tags

| Tag | Answers | Example |
| --- | --- | --- |
| `utm_source` | Which site or sender? | instagram, newsletter |
| `utm_medium` | What kind of channel? | social, email, cpc |
| `utm_campaign` | Which campaign? | new_year_sale |
| `utm_content` | Which link or ad? | story_swipe, top_button |
| `utm_term` | Which paid keyword? | data analyst freelancer |

## What I learned

- Consistent naming matters more than the tags themselves. One spelling per source keeps reports clean.
- Python's `urllib.parse` handles query strings safely, so no manual `?` and `&` joining.
- A simple log turns one-off links into a record of every campaign.

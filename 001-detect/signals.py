"""Reference-free checks. Inputs deliberately exclude answer keys and evidence labels."""

import re
from collections import Counter
from math import ceil


def measure(question, pages, answer, error):
    years = sorted(set(re.findall(r"(?<!\d)(?:19|20)\d{2}(?!\d)", question)))
    filing_years = [re.fullmatch(r"3M_(\d{4})_10K:\d+", p) for p in pages]
    eligible = len(years) == 1 and bool(pages) and all(filing_years)
    mismatch = eligible and all(m[1] != years[0] for m in filing_years)
    failed = bool(error) or not (answer or "").strip()
    refused = not failed and answer.strip().rstrip(".").upper() == "INSUFFICIENT"
    return {
        "year": years[0] if len(years) == 1 else None,
        "period_checked": int(eligible),
        "period_gap": int(mismatch),
        "failed": int(failed),
        "refusal": int(refused),
        "review": int(mismatch and not (failed or refused)),
    }


def summarize(events):
    counts = Counter()
    for event in events:
        counts.update(event["metrics"])
    times = sorted(e["metrics"]["latency_ms"] for e in events)
    return {
        "attempts": len(events),
        "completed": len(events) - counts["failed"],
        "failed": counts["failed"],
        "checked": counts["period_checked"],
        "gaps": counts["period_gap"],
        "refusals": counts["refusal"],
        "review": counts["review"],
        "p95_ms": times[ceil(0.95 * len(times)) - 1] if times else None,
    }

# HOW DO YOU KNOW YOUR RAG SYSTEM IS FAILING IN PRODUCTION?

**Intelligence in Production · Deep Dive #001 · Detect**

A dashboard flags 10% of requests. How many actually failed? Reviewing only the alerts leaves every missed failure invisible.

[Read the research plan](PLAN.md) · [Progress](PROGRESS.md) · [Series overview](../README.md) · [Next · Act](../002-act/README.md)

## Try the hypothetical audit

Run from the repository root with Python 3.12. This example needs no model, network access or private data.

```bash
python3 001-detect/audit_example.py
```

| Group | Tasks | Randomly reviewed | Confirmed failures |
| --- | ---: | ---: | ---: |
| Flagged | 1,000 | 100 | 30 |
| Unflagged | 9,000 | 300 | 6 |

The two groups account for 10% and 90% of traffic. Weighting their observed failure rates by traffic gives **4.8%** with a standard error of **0.84 percentage points**. The calculation assumes independent random samples without replacement within each group and resolved reviews.

## What we plan to test

Hide reference labels during screening. Compare deterministic rules and semantic judges against independent reviews, then simulate different sampling strategies and changes in failure rates. Track missed failures, reviewer workload and uncertainty.

The calculator illustrates the method. We have no production measurements. The [3M case](../002-act/results/REPORT.md) is a benchmark example for discussing what a trace can establish.

# Deep Dive #001 · Detect · Progress

[Overview](README.md) · [Monitoring plan](PLAN.md)

## Completed

- Added a [production monitoring post plan](PLAN.md) before the diagnostic deep dive. Checked four ACL abstracts and PPI documentation. The sampling example is hypothetical. Full-text review remains open. Setup and ingestion produced 412 pages, lint and formatting passed, and all four tests passed.
- Added the audit calculator and two tests when the series split into Detect and Act. The hypothetical audit estimated a 4.8% failure rate. All six repository tests passed.
- Organized the [selection process](PLAN.md) into eight decisions. The synthetic replay covers all three required cases with three reviews. Allowing five reviews catches one additional failure and adds one false alarm. Both sets miss the invented explanation.
- Implemented [MLflow monitoring](README.md) for FinanceBench and separate operator probes. Fresh CPU run `e0ebbd9919ca4d2f95d6b632ebf4a041` used 412 pages. Five requests completed, two had filing-year gaps, four abstained and one entered the review queue. These overlapping counts describe benchmark traffic only. The local probe abstained.
- Confirmed idempotent reimport, MLflow experiment access and interactive filters on live and exported dashboards at 390 and 1366 pixels. All 16 tests passed with the monitor group installed. Lint and formatting passed.
- Added a Docker Compose workflow for local Qwen3, BM25, FastAPI, MLflow with PostgreSQL, Prometheus and Grafana. `make demo` checks MLflow per batch and Grafana against the API session counters. `make ask` separates operator probes from the benchmark.
- Fresh volumes produced 412 pages. Batch `ab3ceb7e1d304b0fb1729aea8f067709` completed five requests in about 5 minutes on this CPU. All five had checkable years. Two had gaps, four abstained and #01226 entered review. The groups overlap. No generation or tracking errors occurred. All seven benchmark counters matched through Grafana, with mean retrieval and generation time of 62.9 seconds. These measurements describe one development batch. Lint, formatting, Compose validation and 19 tests passed.
- Verified a separate operator probe and six finished MLflow runs in PostgreSQL. The live request monitor and offline HTML snapshot passed filter and batch selection checks at 390 and 1366 pixels.
- Simplified both quick starts to `make demo` and documented the success messages. Rechecked all seven Grafana counters against the running API. Ingestion reproduced 412 pages and all 19 tests passed.

## Next

Verify the full papers and sampling methods. Compare rules and semantic judges on fresh examples with labels hidden during screening. Keep simulated results separate from production estimates.

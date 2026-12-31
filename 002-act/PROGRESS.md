# Deep Dive #002 · Act · Progress

[Overview](README.md) · [Experiment plan](PLAN.md)

## Milestones

- Phase 0 partial. Recorded protocol, company split, dataset provenance and literature status. Primary-paper verification and a current contradictory-literature search remain blocked by network access. No explicit upstream redistribution license found. Keep source data private.
- Phase 1 implemented. Locked Python package, structured JSON events, Make, Compose and CI workflow. Qdrant collections endpoint and generator tested locally. Hosted CI has not run. Software licensing remains an owner decision.
- Vertical slice completed. Two 3M reports, five real development IDs and a [manually reviewed trace](results/REPORT.md). Page BM25 minimizes dependencies and exposes evidence provenance. Qdrant is reserved for dense retrieval. Local CPU inference avoids paid API usage.
- README replication check. Documented the CPU workflow and separated optional Qdrant setup. Run `a4266a9ed0b148769a4495972009d070` reproduced the five rankings, zero annotated hits at K=2 and four abstentions. Four tests and lint passed.
- Reframed Deep Dive #002 around diagnosing RAG failures. The next step is to audit the original 3M sources and replay with verified evidence. Setup and ingestion reproduced 412 pages. Lint, formatting and all four tests passed. No new benchmark results.
- Aligned the README with the six experiments in PLAN.md and marked the five-question baseline as the reproducible portion. Ingestion produced 412 pages. Lint, formatting and four tests passed.
- Split the series into #001 Detect and #002 Act. Shared root commands remain in place. All six tests, lint, formatting and Compose validation passed. Ingestion produced 412 pages, the dry run prepared five requests and the saved baseline passed its ranking audit.
- Reorganized the [intervention plan](PLAN.md) around the Detect handoff. Preserved the six comparisons and development protocol. Run `e0ebbd9919ca4d2f95d6b632ebf4a041` passed the ranking audit. Request #01226 is the first replay case. No intervention has been evaluated. Shared validation passed with 16 tests, lint and formatting.
- The shared Docker workflow now replays the original five development questions through the Detect service. Fresh ingestion produced 412 pages. Batch `ab3ceb7e1d304b0fb1729aea8f067709` reproduced both ranked page IDs for every case in `e0ebbd9919ca4d2f95d6b632ebf4a041`. Request #01226 again supplied FY2018 pages 18 and 27 for FY2022. The baseline and split remain unchanged. No intervention was tested. Shared lint, formatting, Compose validation and 19 tests passed.

## Next

Verify sources and inspect statement segmentation and period mismatches on development data. Add controlled oracle runs and numerical grading before scaling. No full benchmark, external publication or deployment recommendation.

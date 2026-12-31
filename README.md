# Intelligence in Production · RAG deep dives

A financial assistant answered a question about 2022 using two pages from 2018. How would you catch that failure in live traffic? Once you found it, what would you fix first?

## Run the demo

You need Docker with Compose v2.24+ and GNU Make. Start Docker and run this command from the repository root.

```bash
make demo
```

The first run downloads the model and filings, starts the services and asks five FinanceBench questions. Allow several minutes on CPU. No API key, GPU or Python installation is required.

1. Wait for **MLflow batch verified** and **Grafana verified** in the terminal.
2. Open [Grafana](http://localhost:3000/d/detect-rag) and select **benchmark**. A fresh run shows **5 requests**.
3. In the [request monitor](http://localhost:8766), select the printed batch and click **Review first**. Our run flagged #01226 for using 2018 pages to answer a 2022 question.

Run `make ask` to try your own question or `make down` to stop the demo and keep the data. See the [Docker guide](001-detect/README.md#run-the-dashboard) for troubleshooting.

## [#001 · HOW DO YOU KNOW YOUR RAG SYSTEM IS FAILING IN PRODUCTION?](001-detect/README.md)

**Detect** failures without a prebuilt gold dataset. Learn what telemetry can establish, how to audit both flagged and unflagged tasks, and how to estimate error rates. The [eight-step plan](001-detect/PLAN.md) walks through signal selection and the [MLflow dashboard](001-detect/README.md#run-the-dashboard) shows real local RAG requests. Try the separate synthetic selection and sampling exercises below.

```bash
python3 001-detect/select_metrics.py --budget 3
python3 001-detect/audit_example.py
```

## [#002 · WHERE TO START WHEN YOUR RAG SYSTEM FAILS](002-act/README.md)

**Act** on a verified failure. Trace the evidence through ingestion, retrieval, context selection and generation. The [six experiments](002-act/PLAN.md) start with a reproducible five-question FinanceBench baseline. The [baseline results](002-act/results/REPORT.md) describe development examples only.

## Optional Python development workflow

Run all commands from the repository root. Both parts share the Python environment, Makefile and local data. Use Python 3.12, uv and GNU Make.

```bash
make setup
make download ingest index
make lint test dry-run
```

The dry run prepares five requests without calling a model. See the [full setup and generation instructions](002-act/README.md#reproduce-the-run) for Docker, model downloads and troubleshooting.

## How the studies connect

Detect documents a verified failure, the expected behavior, source, severity and affected population where known. Act tests possible causes and compares fixes against the same criteria, including regressions and costs.

Both studies preserve the original baseline and company split. Reference labels stay out of ordinary retrieval and generation. We report benchmark results, hypothetical traffic and verified production outcomes separately.

[Detect progress](001-detect/PROGRESS.md) · [Act progress](002-act/PROGRESS.md) · [Dataset and usage notes](002-act/docs/dataset-card.md)

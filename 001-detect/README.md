# HOW DO YOU KNOW YOUR RAG SYSTEM IS FAILING IN PRODUCTION?

**Intelligence in Production · Deep Dive #001 · Detect**

[Eight-step monitoring plan](PLAN.md) · [Progress](PROGRESS.md) · [Series overview](../README.md) · [Next · Act](../002-act/README.md)

A financial assistant answered a FY2022 question from two FY2018 pages. Would you have seen that request in time? Follow the flag from Grafana to a specific request in MLflow. The system runs actual retrieval and generation locally. The traffic comes from FinanceBench and your own test questions.

## Run the dashboard

You need Docker with Compose v2.24+ and GNU Make. Start Docker and run this command from the repository root.

```bash
make demo
```

The first run downloads the 484 MB model and two 3M filings, verifies checksums and starts the services. Allow several minutes on CPU for five questions. When the terminal prints **MLflow batch verified** and **Grafana verified**, open the dashboards below.

| Where to look | What to do |
| --- | --- |
| [Grafana](http://localhost:3000/d/detect-rag) | Start with **benchmark**. Watch the counters change after each generation and the next five-second scrape. Switch to **probe** for your own questions. |
| [Request monitor](http://localhost:8766) | Choose the batch printed by Make and select **Review first**. Inspect the filing years, supplied page IDs and MLflow run ID. |
| [MLflow](http://localhost:5051) | Open **Detect-3M-v1** and match the run ID. PostgreSQL retains the request records across restarts. |
| [Prometheus](http://localhost:9090) | Check target health, query `rag_attempts_total` and inspect the API availability and tracking rules under Alerts. No external notifications are configured. |

**Run `make ask` to try your own question.** Use a non-sensitive test prompt about 3M in FY2018 or FY2022. To call the same endpoint from an application, use this example.

```bash
curl -fsS http://localhost:8766/ask -H 'Content-Type: application/json' \
  -d '{"question":"What was operating income for 3M in FY2022?"}'
```

The API calls the same retrieval and generation functions as the local monitor. Metrics never use reference answers. Each demo creates a new batch in MLflow. Grafana counters accumulate across batches until the API restarts. An empty denominator shows a dash. Grafana and the request monitor therefore answer different questions about the same traffic.

### Running and stopping

Use Linux x86-64 or Docker Desktop with Linux containers. Allow four CPU cores, several GB of memory, disk space for images and volumes, and internet access for the first start.

| Command | Purpose |
| --- | --- |
| `make up` | Start the services without a batch or rebuild after code changes. |
| `make verify-demo` | Recheck Grafana against the current API counters without generating more answers. |
| `make status` | Inspect service health. The one-time preparation container should exit with code 0. |
| `make logs` | Inspect the most recent logs. If a download fails, check access to the upstream registry or source and run `make up` again. |
| `make snapshot` | Export the request monitor as an interactive local file at `results/monitor/compose.html`. |
| `make down` | Stop only the Docker demo. Named volumes retain the model, filings, database, generated credentials, Grafana state and Prometheus history. |

The [Compose stack](../compose.demo.yaml) binds published ports to loopback. The model and database stay internal. Grafana uses a read-only anonymous viewer. Keep this demo on a trusted machine. Do not expose these unauthenticated interfaces to a public network. For a port conflict, stop the conflicting local service or change the host port in the demo Compose file. The original Python workflow below uses separate ports and storage.

### Optional Python workflow

Use Python 3.12, uv, GNU Make and the [baseline prerequisites](../002-act/README.md#reproduce-the-run). Run from the repository root. The monitor dependency group includes the baseline, tests, MLflow, FastAPI and Uvicorn. Run `make monitor-setup` again after a plain `make setup`, which syncs only the baseline environment.

```bash
make monitor-setup
make download ingest
make monitor-model
make monitor-replay
make monitor
```

1. Ingestion checks the pinned snapshot and extracts 412 pages from two 3M filings. The generator uses Docker, a checksummed Qwen3 0.6B GGUF and loopback port 18080. Skip model startup if the named container is already healthy.
2. Replay sends the five development questions to the local model and imports the results into MLflow. This can take several minutes on CPU. For an existing JSONL run, skip both model commands and start the monitor directly.
3. Visit `http://127.0.0.1:8765` on the machine running the demo. Select a replay, choose **Review first** and inspect the requested year and both supplied pages. Expand **MLflow run details** to distinguish the source batch from a single tracking run.
4. In another terminal, run `make monitor-ask` to ask a new question about 3M. The answer prints locally. Select the **local** batch after refreshing. Probes group by UTC day and stay separate from benchmark replays. The dashboard rereads MLflow every 30 seconds. Run `make monitor-import` after generating new JSONL files outside the monitor.
5. Optional · Run `make monitor-mlflow` for the native Tracking UI at `http://127.0.0.1:5050`. Open **Detect-3M-v1** and match the request run ID. Run `make monitor-export` to save the interactive offline snapshot in `results/monitor/detect.html`.
6. Stop the foreground services with Ctrl+C. Stop the named generator you started with `docker stop rag-gap-local`.

## What the request monitor tells you

| Click | Definition | Decision |
| --- | --- | --- |
| Review first | Count of completed, non-refusal responses with a filing-year gap | Prioritize a period and claim check against the filing |
| Filing-year gaps | Requests without the requested filing year / requests with exactly one distinct detected year and parseable, nonempty page IDs | Check the years covered by those pages. A report can discuss earlier periods |
| Abstentions | Explicit INSUFFICIENT responses / completed responses | Sample refusals for answerability, including those with matching years |
| Request failures | Exceptions or blank outputs / recorded attempts | Inspect exceptions and service health |

Each card filters the table. The header shows check coverage and nearest-rank p95 latency. On five attempts p95 is simply the maximum. The [rules](signals.py) never use reference answers, annotated pages or exact-match scores. Year extraction is a simple four-digit pattern and can mistake amounts for years. A matching year does not prove correctness. The refusal check depends on the baseline prompt convention.

**Example from a local run.** All five requests completed. Two lacked a matching filing year, four abstained and one answered despite a year gap. These groups overlap. Request #01226 is the [case handed to Act](../002-act/PLAN.md#first-replay). Verify it independently before assigning a cause. These figures describe a small development batch.

## Where the data goes

The [adapter](monitor.py) writes one MLflow run per request. The optional Python workflow stores it in `results/monitor/tracking.db`. It records versions, IDs, selected page identifiers, detected year, error class, flags and latency. MLflow FINISHED means logging succeeded. Read the failed metric for request status. Sequential imports deduplicate by batch and case. Use one importer at a time.

Keep the SQLite database, exported HTML, raw JSONL and model files local. The MLflow records omit question text, response text, source excerpts and answers from the benchmark key. The [raw benchmark outputs](../002-act/docs/dataset-card.md) include sensitive source material and stay ignored by Git.

In Docker the same request records go through the MLflow service to PostgreSQL. This is a single-machine engineering demo. For a live deployment, instrument the production request boundary, reconcile attempted requests against independent gateway counts, isolate monitoring failures from serving, enforce access and retention controls and replace full-history reads with bounded queries. Calibrate alarms on independently reviewed traffic first.

## Choose signals with a review budget

```bash
python3 001-detect/select_metrics.py --budget 3
python3 001-detect/select_metrics.py --budget 5
```

These commands use synthetic controlled failures. Compare the extra failure caught, cost in reviews and remaining blind spot. The [plan](PLAN.md) explains why the structured arithmetic check cannot be inferred from the live model’s free-text output. Neither this exercise nor the audit below writes to MLflow.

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

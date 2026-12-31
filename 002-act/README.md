# WHERE TO START WHEN YOUR RAG SYSTEM FAILS

**Intelligence in Production · Deep Dive #002**

[Previous · Detect](../001-detect/README.md) · [Series overview](../README.md)

We asked a model why 3M’s operating margin changed in **2022**. It confidently argued that the metric was unsuitable. Both pages in its prompt came from **2018**.

**What would you fix first?** The wrong year gives us a clue. We still need to find out whether the model could explain the change with the right evidence.

This deep dive uses FinanceBench to show how to diagnose a retrieval-augmented generation (RAG) system. Start with one failed answer. Check the original filing, inspect what survived parsing, compare the search results with the final prompt, then replay the question with verified evidence.

[Reproduce the run](#reproduce-the-run) · [Read the results](#read-the-results) · [Full experiment plan](PLAN.md) · [Setup diagram](#setup-diagram) · [Troubleshooting](#troubleshooting)

## Six experiments

**Available today** — You can reproduce the five-question baseline from experiment 1 using two 3M annual reports. The broader audit and experiments 2–6 are planned.

| Experiment | What we’ll test |
| --- | --- |
| 1. Baseline and failure audit | Trace answers back to the filings. Where does usable evidence first disappear, and how often does the model abstain or give a wrong answer? |
| 2. Verified evidence | Ask the same model with retrieved passages, human-verified passages and no passages. Which answers change? |
| 3. Parsing and chunking | Check table headers, units and years against the PDF. Does grouping financial statements into chunks preserve facts that page boundaries split apart? |
| 4. Retrieval and reranking | Compare BM25, dense and hybrid search. Test reranking and retrieval depth separately. Which newly recovered passages lead to correct answers? |
| 5. Context construction | Hold search results and the token budget fixed. Test year and company filters, ordering, deduplication and compression. When do these choices remove useful evidence? |
| 6. Generation and verification | Keep the evidence fixed. Try a second model, calculator access and claim verification one at a time. Which errors persist? |

We’ll track **fixes and regressions on the same questions**. For each change, we’ll weigh correctness and evidence support against latency, tokens, cost and maintenance effort. The goal is to help engineers decide which change to try first and how to tell whether it worked.

## Reproduce the run

Use a Linux x86-64 machine with Python 3.12, [uv](https://docs.astral.sh/uv/getting-started/installation/), Git, GNU Make, Bash, curl and sha256sum. For answer generation, start Docker with [Compose v2](https://docs.docker.com/compose/install/) and leave port 8080 free.

**No GPU, API key or .env file is required.** The first run needs internet access for packages, FinanceBench, the model weights (about 484 MB) and the container image. The tested environment used four CPU cores, 32 GiB of RAM and uv 0.13.9.

### 1. Clone and install

```bash
git clone https://github.com/Intelligence-in-Production/rag-retrieval-answer-gap.git
cd rag-retrieval-answer-gap
make setup
```

Run the remaining commands in this directory. Make uses the Python environment in `.venv` automatically.

### 2. Prepare the reports and check retrieval

```bash
make download ingest index
make lint test dry-run
```

| Checkpoint | What you should see |
| --- | --- |
| Download | Checksums pass for the 150-question sample and two 3M annual reports. |
| Ingest | The parser prints `412`, the number of nonempty pages in `data/cache/pages.json`. |
| Index | The in-memory BM25 index builds successfully. No index file is expected. |
| Test | Four tests pass with the data present. |
| Dry run | Five JSON lines estimate prompt sizes and output limits. No model requests are sent. |

**Working without Docker?** You can stop here. The next step runs the local language model.

### 3. Generate five answers

```bash
make model-up
make smoke
```

Wait for the health check to return `{"status":"ok"}`. The runner prints a JSON line after each question. All five lines should show the same output path and `"error": null`. This means the requests completed. Answer quality is evaluated separately.

### 4. Verify the run

After a successful smoke run, select the newest local result and audit it.

```bash
RUN=$(basename "$(ls -t results/raw/*.jsonl | head -n 1)" .jsonl)
make report RUN="$RUN"
```

The report rebuilds the ranking, checks the saved scores and prints one row per question. To inspect the original question IDs, selected pages, generated answers and references in a readable format, run this in the same shell.

```bash
.venv/bin/python -m json.tool --json-lines "results/raw/$RUN.jsonl"
```

When finished, stop the Compose services. Downloaded files and local results stay on disk.

```bash
make infra-down
```

## Read the results

The [first run and manual review](results/REPORT.md) provide a comparison point. Generated wording and latency can vary.

| Baseline measure | Observed | Interpretation |
| --- | ---: | --- |
| Completed requests | 5/5 | All five questions reached the model. |
| Annotated evidence hit at K=2 | 0/5 | Neither selected page matched an annotated page for any question. |
| Abstentions | 4/5 | The model reported insufficient information. |
| Correct answers after manual review | 0/5 | The one substantive answer missed the drivers of the margin change. |

**Trace the opening example.** Find `financebench_id_01226` in the output. The selected page IDs were `3M_2018_10K:18` and `3M_2018_10K:27`. The annotated page `3M_2022_10K:26` ranked **23rd**. Page indices start at zero. Ranks start at one.

That was the highest-ranked annotated page across all five questions. Even a cutoff of 20 would have missed every annotated page in these rankings. We did not generate answers at those other cutoffs. Unannotated pages can still contain useful evidence.

The report’s `exact_match` compares text after trimming whitespace and ignoring case. A paraphrase can fail that check. Manual review is recorded separately, and unmeasured fields in the raw output remain null.

## Setup diagram

```mermaid
flowchart TD
    PDFs["3M annual reports · 2018 and 2022"] --> Parser["PyMuPDF · 412 pages"]
    Parser --> Rank["BM25 · rank pages in memory"]
    Sample["FinanceBench · 150 questions"] --> Split["Frozen split by company"]
    Split --> Dev["40 development questions"]
    Split --> Held["110 held out · unused"]
    Dev --> Five["First five development questions"]
    Five --> Rank
    Rank --> Context["Top two pages"]
    Five --> Prompt["Question and page text"]
    Context --> Prompt
    Prompt --> Model["Local Qwen3 0.6B via llama.cpp"]
    Model --> Eval["Evaluate answer and evidence"]
    Context --> Eval
    Sample -.->|Reference answers and annotated pages| Eval
    Eval --> File["Local JSONL · one record per question"]
    File --> Audit["Rank audit and manual review"]
```

## Design choices

| Choice | Why we use it | Trade-off |
| --- | --- | --- |
| [Make](../Makefile) and [uv](../uv.lock) | Short commands run the same Python modules with locked dependencies. | Make coordinates local tasks. Experiment logic lives in [Python](src/rag_gap/). |
| [Pinned data](../data/manifests/) and a company-level split | Checksums detect source changes. Each company belongs to one split. | The five examples all cover 3M, so they cannot establish performance across companies. |
| One PDF page per chunk | A retrieved page maps directly to a document and evidence annotation. | Tables can lose column alignment during extraction. |
| BM25 across both years | A CPU baseline makes lexical matches and wrong-year retrieval easy to inspect. | There is no fiscal-year filter or semantic reranker. |
| [Local Qwen3](../compose.yaml) with [fixed settings](configs/smoke.yaml) | The quantized model runs locally with a fixed seed and a 128-token output limit. | A small model can struggle even when the right page is present. |
| Separate retrieval and answer checks | Page recall, abstention and answer quality describe different failures. | Establishing factual correctness still takes human review. |

**Where is Qdrant?** The baseline builds its index in memory on each run. You can check the optional vector database with `make infra-up` on port 6333. It is reserved for future dense retrieval experiments.

## Troubleshooting

| Symptom | What to do |
| --- | --- |
| Tests skip data checks | Run `make download ingest test` from the repository root. |
| Download fails a checksum | Compare the named file with [the manifest](../data/manifests/SHA256SUMS). Move a corrupted copy aside and retry the download. Keep the pinned hashes intact. |
| Model fails to start | Check `docker info`, `docker compose version` and `docker compose logs generator`. Free port 8080 and retry `make model-up`. |
| Endpoint approval error | For a local run, remove any `OPENAI_BASE_URL` override from the shell and local `.env`. The default is `http://127.0.0.1:8080/v1`. |
| Report says the run is incomplete | Inspect the raw file for errors. Fix the cause and rerun `make smoke`. Each invocation creates a new run ID. |
| Ranking drift after parser changes | Run `make ingest` to refresh the cache, then generate a new run. Keep the original results for comparison. |

## Data and research notes

Keep raw reports, reference answers, credentials and generated traces local. The upstream sample has no explicit redistribution license. Review the [dataset card](docs/dataset-card.md) before sharing data. Obtain approval before sending data to an external service or using paid inference.

Read the [experimental protocol](docs/experimental-protocol.md) for the planned retrieval-depth comparisons, the [literature review](docs/literature-review.md) for source verification status and [progress notes](../PROGRESS.md) for remaining work.

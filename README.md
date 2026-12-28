# When better retrieval doesn't mean better answers

Deep Dive 001 investigates whether recovering more supporting evidence changes answer quality in financial QA. Start with the [development result](results/REPORT.md), [protocol](docs/experimental-protocol.md) and [dataset restrictions](docs/dataset-card.md).

## Reproduce the CPU smoke run

Use Linux x86-64, Python 3.12, uv 0.13.9, GNU Make, Bash, curl, sha256sum and Docker Compose v2. Run from the checkout root. No key is needed. The model download is about 484 MB plus the container images.

```bash
make setup
make infra-up
make download ingest index
make lint test dry-run
make model-up
make smoke
# Substitute the filename stem printed by smoke
make report RUN=<run_id>
make infra-down
```

Qdrant is a Phase 1 readiness check. The sparse baseline runs in memory. The index target validates construction and each run rebuilds it from cached pages. Run ingest again after parser changes. Tests requiring real data skip until download and ingest complete. Dry run estimates input length at four characters per token. Smoke writes one local JSONL per invocation and exits unsuccessfully if a request fails. Reruns start a new experiment.

The default endpoint is a loopback llama.cpp server with reasoning disabled. The image digest is in compose.yaml. scripts/model.sh verifies the GGUF layer of Docker Hub ai/qwen3:0.6B-Q4_K_M. Only configure .env for a trusted OpenAI-compatible endpoint. Set the matching model in configs/smoke.yaml. Nondefault URLs require explicit --allow-endpoint on the Python module. Obtain approval for paid inference and data transfer first. Never commit keys or raw data.

[Progress](PROGRESS.md) tracks limitations. [PLAN.md](PLAN.md) is the roadmap. Benchmark and serving commands there are future work.

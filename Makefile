export UV_CACHE_DIR ?= $(CURDIR)/.uv-cache
PY = .venv/bin/python
.PHONY: setup infra-up infra-down model-up download ingest index test lint smoke dry-run
setup:
	uv sync --locked
infra-up:
	docker compose up -d qdrant
	curl -fsS --retry 20 --retry-connrefused --retry-delay 1 http://127.0.0.1:6333/collections
model-up:
	mkdir -p data/raw
	bash scripts/model.sh
	docker compose up -d generator
	curl -fsS --retry 60 --retry-connrefused --retry-delay 1 http://127.0.0.1:8080/health
infra-down:
	docker compose --profile local down
download:
	$(PY) -m rag_gap.data
ingest:
	$(PY) -m rag_gap.data ingest
index:
	$(PY) -m rag_gap.run --index
test:
	.venv/bin/pytest -q
lint:
	.venv/bin/ruff check 001-detect 002-act
	.venv/bin/ruff format --check 001-detect 002-act
smoke:
	$(PY) -m rag_gap.run
dry-run:
	$(PY) -m rag_gap.run --dry-run
.PHONY: report
report:
	$(PY) -m rag_gap.report "results/raw/$(RUN).jsonl"

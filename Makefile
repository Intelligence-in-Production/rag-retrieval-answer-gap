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

.PHONY: monitor-setup monitor-import monitor monitor-ask monitor-mlflow monitor-model
monitor-setup:
	uv sync --locked --group monitor
monitor-import:
	$(PY) 001-detect/monitor.py import
monitor:
	$(PY) 001-detect/monitor.py serve
monitor-ask:
	$(PY) 001-detect/monitor.py ask
monitor-mlflow:
	MLFLOW_ENABLE_TELEMETRY=false .venv/bin/mlflow ui --backend-store-uri sqlite:///results/monitor/tracking.db --host 127.0.0.1 --port 5050
monitor-model:
	mkdir -p data/raw
	bash scripts/model.sh
	docker compose run -d --rm --name rag-gap-local -p 127.0.0.1:18080:8080 generator
	curl -fsS --retry 60 --retry-all-errors --retry-delay 1 http://127.0.0.1:18080/health
.PHONY: monitor-export monitor-replay
monitor-export:
	$(PY) 001-detect/monitor.py export
monitor-replay:
	@status=0; OPENAI_API_KEY='' OPENAI_BASE_URL=http://127.0.0.1:18080/v1 $(PY) -m rag_gap.run --allow-endpoint || status=$$?; \
	$(PY) 001-detect/monitor.py import || exit 1; exit $$status

# Standalone Docker demo. The host only needs Make and Docker Compose.
DEMO = docker compose -f compose.demo.yaml
ifdef CODEX_PROXY_CERT
DEMO += -f compose.cloud.yaml
endif

.PHONY: up ready demo ask verify-demo down status logs snapshot
up:
	$(DEMO) up --build -d --wait --wait-timeout 900
	@echo "Grafana http://localhost:3000/d/detect-rag  |  Request monitor http://localhost:8766"
	@echo "MLflow http://localhost:5051  |  Prometheus http://localhost:9090"

ready:
	@if [ "$$($(DEMO) ps --status running --format '{{.Health}}' | grep -cx healthy)" != 6 ]; then $(MAKE) up; fi

demo: ready
	$(DEMO) exec -T api python 001-detect/demo.py
	@$(MAKE) --no-print-directory verify-demo
	@echo "Grafana http://localhost:3000/d/detect-rag  |  Request monitor http://localhost:8766"

ask: ready
	@$(DEMO) exec -T api python -c "import httpx; q = input('Ask about 3M FY2018 or FY2022: '); r = httpx.post('http://127.0.0.1:8765/ask', json={'question': q}, timeout=300, trust_env=False); print(r.text if r.is_error else r.json()['answer']); exit(int(r.is_error))"
	@echo "Select probe in Grafana to see this request."

verify-demo:
	$(DEMO) exec -T api python - < 001-detect/stack/verify.py

status:
	$(DEMO) ps -a

logs:
	$(DEMO) logs --tail 80

snapshot:
	$(DEMO) exec -T api python -c "import sys; sys.path.insert(0,'001-detect'); import monitor; monitor.ROOT.mkdir(exist_ok=True,parents=True); monitor.export(monitor.store('http://mlflow:5000'))"
	mkdir -p results/monitor
	$(DEMO) cp api:/app/results/monitor/detect.html results/monitor/compose.html

down:
	$(DEMO) down

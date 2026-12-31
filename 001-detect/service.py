"""Local RAG service for the Compose demo. Keep labels and text out of telemetry."""

import json
import logging
import time
import uuid
from datetime import datetime, timezone

import yaml
from fastapi import HTTPException, Response
from prometheus_client import CollectorRegistry, Counter, Histogram, generate_latest
from prometheus_client.exposition import CONTENT_TYPE_LATEST
from pydantic import BaseModel, StringConstraints
from typing import Annotated
from rag_gap.data import CACHE, download
from rag_gap.run import index, retrieve
from monitor import CONFIG, dashboard, generate, record, store
from signals import measure


class Question(BaseModel):
    question: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)
    ]


class Metrics:
    def __init__(self):
        self.registry = CollectorRegistry()
        descriptions = {
            "attempts": "RAG requests attempted",
            "period_checked": "Requests with a checkable year",
            "period_gap": "No matching fiscal year among selected filing IDs",
            "review": "Substantive answers with a filing-year gap",
            "refusal": "Explicit abstentions",
            "failed": "Errors or empty responses",
            "tracking_errors": "Requests that could not be logged to MLflow",
        }
        self.counters = {
            key: Counter("rag_" + key, desc, ["source"], registry=self.registry)
            for key, desc in descriptions.items()
        }
        self.duration = Histogram(
            "rag_request_seconds",
            "Retrieval and generation, excluding tracking",
            ["source"],
            buckets=(1, 5, 10, 20, 30, 45, 60, 90, 120, 180, 240, 300),
            registry=self.registry,
        )
        for source in ("benchmark", "probe"):
            for counter in self.counters.values():
                counter.labels(source)
            self.duration.labels(source)

    def observe(self, source, values, seconds):
        self.duration.labels(source).observe(seconds)
        self.counters["attempts"].labels(source).inc()
        for key in ("period_checked", "period_gap", "review", "refusal", "failed"):
            self.counters[key].labels(source).inc(values[key])


def create_app():
    db = store("http://mlflow:5000")
    app = dashboard(db)
    metrics = Metrics()
    cfg = yaml.safe_load(CONFIG.read_text())
    questions = [(row.financebench_id, row.question) for row in download()]
    pages = json.loads(CACHE.read_text())
    bm = index(pages)

    @app.get("/health")
    def health():
        return {"pages": len(pages), "questions": len(questions), "model": cfg["model"]}

    @app.get("/metrics")
    def scrape():
        return Response(
            generate_latest(metrics.registry),
            headers={"Content-Type": CONTENT_TYPE_LATEST},
        )

    def run(question, source, case, batch):
        start = time.perf_counter()
        timestamp = datetime.now(timezone.utc).isoformat()
        ids, answer, error = [], None, None
        try:
            ids = retrieve(question, pages, bm, cfg["top_k"])
            answer = generate(question, pages, ids, cfg, "http://model:8080/v1")
        except Exception as exc:
            error = type(exc).__name__
        elapsed = time.perf_counter() - start
        values = measure(question, ids, answer, error)
        metrics.observe(source, values, elapsed)
        rid = None
        try:
            rid = record(
                db,
                batch=batch,
                case=case,
                timestamp=timestamp,
                question=question,
                pages=ids,
                answer=answer,
                error=error,
                latency=round(elapsed * 1000, 2),
                config=cfg,
                version="compose-v1",
                source=source,
            )
        except Exception as exc:
            metrics.counters["tracking_errors"].labels(source).inc()
            logging.error("MLflow tracking failed (%s)", type(exc).__name__)
        if error:
            raise HTTPException(status_code=502, detail=error)
        return {
            "case": case,
            "answer": answer,
            "pages": ids,
            "signals": values,
            "run_id": rid,
        }

    @app.post("/ask")
    def ask(body: Question):
        day = datetime.now(timezone.utc).date()
        return run(body.question, "probe", uuid.uuid4().hex[:12], f"local-{day}")

    @app.post("/benchmark/{batch}/{number}")
    def benchmark(batch: uuid.UUID, number: int):
        if not 0 <= number < len(questions):
            raise HTTPException(status_code=404, detail="Unknown development question")
        case, question = questions[number]
        result = run(question, "benchmark", case, batch.hex)
        # Benchmarks only expose IDs and flags to the operator.
        result.pop("answer")
        return result

    return app

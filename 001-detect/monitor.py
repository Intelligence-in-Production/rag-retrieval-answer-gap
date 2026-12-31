"""Local MLflow tracking for the 3M pipeline. Run from the repository root."""

import argparse
import json
import os
import re
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

import httpx
import yaml
from rag_gap.data import CACHE, REV, download
from rag_gap.run import index, prompt, retrieve
from signals import measure, summarize

ROOT = Path("results/monitor").resolve()
EXPERIMENT = "Detect-3M-v1"
CONFIG = Path("002-act/configs/smoke.yaml")
PORT = 18080


def store(uri=None):
    os.environ["MLFLOW_ENABLE_TELEMETRY"] = "false"
    from mlflow import MlflowClient

    if uri is None:
        ROOT.mkdir(parents=True, exist_ok=True)
    client = MlflowClient(tracking_uri=uri or f"sqlite:///{ROOT / 'tracking.db'}")
    exp = client.get_experiment_by_name(EXPERIMENT)
    eid = (
        exp.experiment_id
        if exp
        else client.create_experiment(
            EXPERIMENT, artifact_location=None if uri else (ROOT / "artifacts").as_uri()
        )
    )
    return client, eid


def record(
    db,
    *,
    batch,
    case,
    timestamp,
    question,
    pages,
    answer,
    error,
    latency,
    config,
    version,
    source,
):
    from mlflow.entities import Metric, Param

    client, eid = db
    metrics = measure(question, pages, answer, error)
    params = {
        "year": metrics.pop("year") or "unknown",
        "batch": batch,
        "case": case,
        "source": source,
        "timestamp": timestamp,
        "model": config["model"],
        "k": config["top_k"],
        "pages": ", ".join(pages),
        "corpus": REV,
        "version": version,
        "error": error or "",
    }
    metrics["latency_ms"] = float(latency)
    ms = int(datetime.fromisoformat(timestamp).timestamp() * 1000)
    run = client.create_run(eid, run_name=f"{source} / {case}", start_time=ms)
    rid = run.info.run_id
    try:
        client.log_batch(
            rid,
            metrics=[Metric(k, v, ms, 0) for k, v in metrics.items()],
            params=[Param(k, str(v)) for k, v in params.items()],
        )
    except Exception:
        client.set_terminated(rid, status="FAILED")
        raise
    client.set_terminated(rid, end_time=ms + round(latency))
    return rid


def events(db):
    client, eid = db
    token = None
    while True:
        runs = client.search_runs(
            [eid],
            "attributes.status = 'FINISHED'",
            order_by=["attributes.start_time DESC"],
            page_token=token,
        )
        for run in runs:
            yield {
                **run.data.params,
                "metrics": run.data.metrics,
                "id": run.info.run_id,
            }
        token = runs.token
        if not token:
            return


def ingest(db):
    questions = {r.financebench_id: r.question for r in download()}
    seen = {(e["batch"], e["case"]) for e in events(db)}
    count = 0
    for path in sorted(Path("results/raw").glob("*.jsonl")):
        if not re.fullmatch("[a-f0-9]{32}", path.stem):
            continue
        for line in path.read_text().splitlines(keepends=True):
            if not line.endswith("\n"):
                continue  # concurrent writer, wait for the next import
            r = json.loads(line)
            if (
                r.get("experiment_id") != "smoke"
                or r.get("dataset_version") != REV
                or r.get("dataset_split") != "development"
            ):
                continue
            key = path.stem, r["question_id"]
            if key in seen:
                continue
            if r["run_id"] != path.stem or key[1] not in questions:
                raise ValueError(f"Unexpected run or case in {path}")
            record(
                db,
                batch=path.stem,
                case=key[1],
                timestamp=r["timestamp"],
                question=questions[key[1]],
                pages=r["selected_chunk_ids"],
                answer=r["generated_answer"],
                error=r["error"],
                latency=r["latency_ms"],
                config=r["config"],
                version=r["source_sha256"],
                source="benchmark",
            )
            seen.add(key)
            count += 1
    print(f"Imported {count} new requests into {EXPERIMENT}")


def generate(question, pages, ids, cfg, base):
    with httpx.Client(timeout=240, trust_env=False) as client:
        response = client.post(
            f"{base}/chat/completions",
            json={
                **{k: v for k, v in cfg.items() if k != "top_k"},
                "messages": [{"role": "user", "content": prompt(question, pages, ids)}],
            },
        )
        answer = response.raise_for_status().json()["choices"][0]["message"]["content"]
        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("Empty answer")
    return answer


def ask(db, question):
    """Send one operator probe to the local generator. Never persist the prompt or answer."""
    pages = json.loads(CACHE.read_text())
    bm = index(pages)
    cfg = yaml.safe_load(CONFIG.read_text())
    timestamp = datetime.now(timezone.utc).isoformat()
    start = time.perf_counter()
    ids, answer, error = [], None, None
    try:
        ids = retrieve(question, pages, bm, cfg["top_k"])
        answer = generate(question, pages, ids, cfg, f"http://127.0.0.1:{PORT}/v1")
    except Exception as exc:
        error = type(exc).__name__
        raise
    finally:
        latency = (time.perf_counter() - start) * 1000
        record(
            db,
            batch="local-" + timestamp[:10],
            case=uuid.uuid4().hex[:12],
            timestamp=timestamp,
            question=question,
            pages=ids,
            answer=answer,
            error=error,
            latency=latency,
            config=cfg,
            version="probe-v1",
            source="probe",
        )
    print(answer)


def batches(db):
    grouped = {}
    for event in events(db):
        grouped.setdefault(event["batch"], []).append(event)
    return [
        {"id": key, "summary": summarize(rows), "events": rows}
        for key, rows in grouped.items()
    ]


def export(db):
    template = Path(__file__).with_name("dashboard.html").read_text()
    data = json.dumps(batches(db)).replace("<", r"\u003c")
    path = ROOT / "detect.html"
    path.write_text(
        template.replace("const snapshot = null;", f"const snapshot = {data};")
    )
    print(path)


def dashboard(db):
    from fastapi import FastAPI
    from fastapi.responses import FileResponse

    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

    @app.get("/")
    def home():
        return FileResponse(Path(__file__).with_name("dashboard.html"))

    @app.get("/api/batches")
    def api_batches():
        return batches(db)

    return app


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["import", "serve", "ask", "export"])
    cmd = parser.parse_args().command
    db = store()
    if cmd == "ask":
        ask(db, input("Ask about the 3M FY2018 or FY2022 reports: ").strip())
    else:
        ingest(db)
        if cmd == "export":
            export(db)
        elif cmd == "serve":
            import uvicorn

            uvicorn.run(dashboard(db), host="127.0.0.1", port=8765)

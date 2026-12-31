import json
from types import SimpleNamespace

import pytest

import monitor
from signals import measure, summarize

OLD = "3M_2018_10K:18"
CURRENT = "3M_2022_10K:26"


def test_gap_is_a_screen_even_when_the_model_abstains():
    assert measure("FY2022", [OLD], "Explanation", None)["review"]
    assert not measure("FY2022", [OLD, CURRENT], "Explanation", None)["period_gap"]
    refusal = measure("FY2022", [OLD], "INSUFFICIENT.", None)
    assert refusal["period_gap"] and refusal["refusal"] and not refusal["review"]


@pytest.mark.parametrize(
    "query,pages",
    [
        ("FY2018 vs FY2022", [OLD]),
        ("No year", [OLD]),
        ("FY2022", []),
        ("FY2022", [OLD, "unknown"]),
    ],
)
def test_missing_or_ambiguous_metadata(query, pages):
    result = measure(query, pages, "text", None)
    assert not result["period_checked"] and not result["period_gap"]


def test_service_errors_are_not_refusals():
    records = [
        measure("FY2022", [OLD], answer, error)
        for answer, error in [(None, "Timeout"), (" ", None), ("INSUFFICIENT", None)]
    ]
    summary = summarize(
        [{"metrics": dict(row, latency_ms=n)} for n, row in enumerate(records)]
    )
    assert summary["failed"] == 2 and summary["completed"] == summary["refusals"] == 1
    assert summary["review"] == 0 and summary["p95_ms"] == 2
    assert summarize([])["p95_ms"] is None


def test_mlflow_reimport_and_redaction(tmp_path, monkeypatch):
    pytest.importorskip("mlflow")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(monitor, "ROOT", tmp_path / "db")
    monkeypatch.setattr(
        monitor,
        "download",
        lambda: [
            SimpleNamespace(financebench_id="id", question="private question FY2022")
        ],
    )
    db = monitor.store()
    raw = tmp_path / "results/raw"
    raw.mkdir(parents=True)
    run = "f" * 32
    row = dict(
        run_id=run,
        experiment_id="smoke",
        dataset_version=monitor.REV,
        dataset_split="development",
        question_id="id",
        timestamp="2025-01-01T00:00:00+00:00",
        selected_chunk_ids=[OLD],
        generated_answer="private response",
        reference_answer="private reference",
        error=None,
        latency_ms=1,
        config={"model": "fixture", "top_k": 1},
        source_sha256="fixture",
    )
    (raw / f"{run}.jsonl").write_text(json.dumps(row) + "\n")
    monitor.ingest(db)
    monitor.ingest(db)
    (batch,) = monitor.batches(db)
    assert batch["summary"]["attempts"] == batch["summary"]["review"] == 1
    assert "private" not in json.dumps(batch)
    monitor.export(db)
    html = (monitor.ROOT / "detect.html").read_text()
    assert run in html and "private response" not in html

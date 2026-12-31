"""No Docker or external calls. Fixtures exercise the real API and scrape output."""

from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

import pytest


@pytest.fixture
def api(monkeypatch, tmp_path):
    pytest.importorskip("prometheus_client")
    pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    import service

    cache = tmp_path / "pages.json"
    cache.write_text('{"3M_2018_10K:18": "FY2018 report"}')
    monkeypatch.setattr(service, "CACHE", cache)
    monkeypatch.setattr(service, "store", lambda uri: None)
    monkeypatch.setattr(
        service,
        "download",
        lambda: [
            SimpleNamespace(financebench_id="case1", question="FY2022 test question")
        ],
    )
    monkeypatch.setattr(service, "record", lambda *args, **kwargs: "logged")
    monkeypatch.setattr(service, "generate", lambda *args: "Fixture response")
    return TestClient(service.create_app())


def test_benchmark_and_probes_stay_separate(api):
    batch = uuid4().hex
    assert api.get("/health").json()["questions"] == 1
    assert api.post(f"/benchmark/{batch}/1").status_code == 404
    row = api.post(f"/benchmark/{batch}/0").json()
    assert row["signals"]["review"] == 1 and "answer" not in row
    assert api.post("/ask", json={"question": "   "}).status_code == 422
    assert (
        api.post("/ask", json={"question": "FY2018 test"}).json()["signals"]["review"]
        == 0
    )
    scrape = api.get("/metrics").text
    assert 'rag_review_total{source="benchmark"} 1.0' in scrape
    assert 'rag_review_total{source="probe"} 0.0' in scrape
    assert 'rag_attempts_total{source="probe"} 1.0' in scrape
    assert "Fixture response" not in scrape and "case1" not in scrape


def test_tracking_outage_does_not_lose_the_response(api, monkeypatch):
    def unavailable(*args, **kwargs):
        raise ConnectionError()

    monkeypatch.setattr("service.record", unavailable)
    row = api.post("/ask", json={"question": "FY2022 test"}).json()
    assert row["run_id"] is None and row["answer"] == "Fixture response"
    assert 'rag_tracking_errors_total{source="probe"} 1.0' in api.get("/metrics").text


def test_generation_failure_is_counted(api, monkeypatch):
    def timeout(*args):
        raise TimeoutError()

    monkeypatch.setattr("service.generate", timeout)
    assert api.post("/ask", json={"question": "FY2022 test"}).status_code == 502
    scrape = api.get("/metrics").text
    assert 'rag_failed_total{source="probe"} 1.0' in scrape
    assert 'rag_review_total{source="probe"} 0.0' in scrape

from pathlib import Path
import json
import pytest
from rag_gap.data import download, CACHE, RAW
from rag_gap.run import evaluate, index, retrieve, prompt


def test_frozen_split():
    split = json.loads(Path("data/manifests/split.json").read_text())
    assert len(split) == 150
    assert list(split.values()).count("development") == 40
    assert list(split.values()).count("held_out") == 110


def test_rank_and_context_boundary():
    pages = {"a": "capital expenditure", "b": "liabilities", "c": "revenue"}
    bm = index(pages)
    assert retrieve("capital", pages, bm, 1) == ["a"]
    assert retrieve("capital", pages, bm, 2)[:1] == ["a"]
    assert "liabilities" not in prompt("capital", pages, ["a"])


@pytest.mark.skipif(
    not (RAW / "questions.jsonl").exists(), reason="requires make download"
)
def test_real_multi_page():
    rows = download()
    assert len(rows) == 5
    row = rows[2]
    score = evaluate(row, ["3M_2022_10K:47"], "INSUFFICIENT")
    assert score["evidence_hit"] and score["evidence_recall"] == pytest.approx(1 / 3)
    assert not score["exact_match"]
    assert evaluate(row, ["3M_2018_10K:47"], row.answer)["evidence_recall"] == 0


@pytest.mark.skipif(not CACHE.exists(), reason="requires make ingest")
def test_real_index():
    pages = json.loads(CACHE.read_text())
    bm = index(pages)
    for row in download():
        assert all(f"{e.doc_name}:{e.evidence_page_num}" in pages for e in row.evidence)
        assert len(set(retrieve(row.question, pages, bm, 2))) == 2

"""Verify a completed smoke run against a fresh ranking of the same cache."""

import json
import sys
from pathlib import Path
from .data import CACHE, download
from .run import index, retrieve, evaluate


def report(path):
    records = [json.loads(line) for line in path.read_text().splitlines()]
    rows = download()
    if len(records) != len(rows):
        raise ValueError("Incomplete smoke run")
    pages = json.loads(CACHE.read_text())
    bm = index(pages)
    for row, record in zip(rows, records, strict=True):
        if (
            record["run_id"] != path.stem
            or record["question_id"] != row.financebench_id
            or record["error"]
            or not record["generated_answer"]
        ):
            raise ValueError(f"Invalid result for {row.financebench_id}")
        ids = retrieve(row.question, pages, bm, len(pages))
        top = ids[: record["top_k"]]
        scores = evaluate(row, top, record["generated_answer"])
        if top != record["retrieved_chunk_ids"] or any(
            record[k] != v for k, v in scores.items()
        ):
            raise ValueError("Ranking or evaluation drift")
        print(
            json.dumps(
                dict(
                    id=row.financebench_id,
                    gold_ranks={g: ids.index(g) + 1 for g in scores["gold_pages"]},
                    recall=scores["evidence_recall"],
                    exact_match=scores["exact_match"],
                    abstained=record["generated_answer"].strip().rstrip(".").upper()
                    == "INSUFFICIENT",
                )
            )
        )


if __name__ == "__main__":
    report(Path(sys.argv[1]))

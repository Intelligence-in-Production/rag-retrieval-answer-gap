import json
import hashlib
import urllib.request
from pathlib import Path
import pymupdf
from pydantic import BaseModel, Field

REV = "cc39aeb4afdf33909ee1412188bf89035950c2eb"
RAW = Path("data/raw")
MAN = Path("data/manifests")
CACHE = Path("data/cache/pages.json")


class Evidence(BaseModel):
    doc_name: str
    evidence_page_num: int = Field(ge=0)
    evidence_text: str


class Record(BaseModel):
    financebench_id: str
    company: str
    doc_name: str
    question: str
    answer: str
    evidence: list[Evidence] = Field(min_length=1)


def download():
    RAW.mkdir(exist_ok=True, parents=True)
    for line in (MAN / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split()
        path = Path(name)
        source = (
            "pdfs/" + path.name
            if path.suffix == ".pdf"
            else "data/financebench_open_source.jsonl"
        )
        if not path.exists():
            with urllib.request.urlopen(
                f"https://raw.githubusercontent.com/FinancialDiets/FinanceBench/{REV}/{source}",
                timeout=60,
            ) as response:
                content = response.read()
            if hashlib.sha256(content).hexdigest() != digest:
                raise ValueError(source)
            with path.open("xb") as out:
                out.write(content)
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    rows = [
        Record.model_validate_json(line)
        for line in (RAW / "questions.jsonl").read_text().splitlines()
    ]
    if len(set(r.financebench_id for r in rows)) != 150 or len(rows) != 150:
        raise ValueError("Invalid snapshot")
    dev = {"3M", "AMD", "Best Buy", "Boeing", "American Express", "Costco"}
    splits = {
        r.financebench_id: "development" if r.company in dev else "held_out"
        for r in rows
    }
    splitfile = MAN / "split.json"
    if not splitfile.exists():
        splitfile.write_text(json.dumps(splits, indent=2) + "\n")
    if json.loads(splitfile.read_text()) != splits:
        raise ValueError("Split drift")
    return [r for r in rows if splits[r.financebench_id] == "development"][:5]


def ingest(rows):
    CACHE.parent.mkdir(exist_ok=True, parents=True)
    pages = {}
    for doc in sorted({r.doc_name for r in rows}):
        with pymupdf.open(RAW / (doc + ".pdf")) as pdf:
            for page in pdf:
                text = page.get_text(sort=True).strip()
                if text:
                    pages[f"{doc}:{page.number}"] = text
                else:
                    print(
                        json.dumps(dict(event="empty_page", doc=doc, page=page.number))
                    )
    CACHE.write_text(json.dumps(pages))
    return pages


if __name__ == "__main__":
    import sys

    rows = download()
    if "ingest" in sys.argv:
        print(len(ingest(rows)))

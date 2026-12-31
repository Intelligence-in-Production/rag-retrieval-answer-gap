"""One-shot preparation of the demo's named volumes."""

import hashlib
import os
import secrets
from pathlib import Path

import httpx
from rag_gap.data import download, ingest


def prepare_model():
    expected = Path("scripts/model.sha256").read_text().strip()
    path = Path("/models/qwen3.gguf")
    if not path.exists():
        token = (
            httpx.get(
                "https://auth.docker.io/token",
                params={
                    "service": "registry.docker.io",
                    "scope": "repository:ai/qwen3:pull",
                },
                timeout=60,
            )
            .raise_for_status()
            .json()["token"]
        )
        # httpx strips Authorization on cross-origin redirects.
        with httpx.stream(
            "GET",
            f"https://registry-1.docker.io/v2/ai/qwen3/blobs/sha256:{expected}",
            headers={"Authorization": f"Bearer {token}"},
            follow_redirects=True,
            timeout=120,
        ) as response:
            response.raise_for_status()
            candidate = path.with_suffix(".part")
            with candidate.open("wb") as output:
                for chunk in response.iter_bytes():
                    output.write(chunk)
    else:
        candidate = path
    with candidate.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError("Qwen3 checksum mismatch")
    if candidate != path:
        candidate.replace(path)
    print("Verified Qwen3")


if __name__ == "__main__":
    password = Path("/credentials/postgres")
    if not password.exists():
        tmp = password.with_suffix(".tmp")
        tmp.write_text(secrets.token_hex(32))
        os.replace(tmp, password)
    prepare_model()
    rows = download()
    # Rebuild from the pinned PDFs when starting the stack.
    print(f"Indexed source pages: {len(ingest(rows))}")

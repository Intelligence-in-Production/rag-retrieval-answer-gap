"""Run the five development questions against the same API used for local probes."""

from uuid import uuid4
import httpx


def main():
    batch = uuid4().hex
    print(
        f"Running FinanceBench batch {batch}. CPU generation can take several minutes."
    )
    errors = 0
    with httpx.Client(
        base_url="http://127.0.0.1:8765", timeout=300, trust_env=False
    ) as api:
        count = api.get("/health").raise_for_status().json()["questions"]
        if count != 5:
            raise SystemExit("Expected five development questions")
        for i in range(count):
            try:
                row = api.post(f"/benchmark/{batch}/{i}").raise_for_status().json()
                flags = row["signals"]
                state = (
                    "review"
                    if flags["review"]
                    else "abstained"
                    if flags["refusal"]
                    else "answered"
                )
                print(f"{i + 1}/{count} {row['case']}  {state}  MLflow {row['run_id']}")
                if not row["run_id"]:
                    errors += 1
            except httpx.HTTPError as exc:
                print(f"Request {i + 1} failed: {exc}")
                errors += 1
        groups = api.get("/api/batches").raise_for_status().json()
        match = next((b for b in groups if b["id"] == batch), None)
        if errors or not match or match["summary"]["attempts"] != count:
            raise SystemExit(
                "Incomplete demo. Check make logs. Any recorded attempts remain available."
            )
        print("MLflow batch verified:", match["summary"])


if __name__ == "__main__":
    main()

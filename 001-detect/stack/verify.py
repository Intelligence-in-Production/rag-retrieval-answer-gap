"""Check that Grafana can read the API's latest benchmark counters via Prometheus."""

import time

import httpx
from prometheus_client.parser import text_string_to_metric_families


def main():
    with httpx.Client(base_url="http://grafana:3000/api/", trust_env=False) as client:
        client.get("dashboards/uid/detect-rag").raise_for_status()
        scrape = client.get("http://127.0.0.1:8765/metrics").raise_for_status()
        expected = {
            sample.name: sample.value
            for family in text_string_to_metric_families(scrape.text)
            for sample in family.samples
            if sample.name.endswith("_total")
            and sample.labels.get("source") == "benchmark"
        }
        if expected.get("rag_attempts_total", 0) < 5:
            raise SystemExit("Run make demo to complete a batch first.")
        # Prometheus scrapes every five seconds. Allow time for a fresh sample.
        for _ in range(15):
            query = '{job="detect",source="benchmark",__name__=~"rag_.*_total"}'
            response = client.get(
                "datasources/proxy/uid/detect-prom/api/v1/query",
                params={"query": query},
            )
            rows = response.raise_for_status().json()["data"]["result"]
            actual = {row["metric"]["__name__"]: float(row["value"][1]) for row in rows}
            if actual == expected:
                print(f"Grafana verified all {len(expected)} benchmark counters.")
                return
            time.sleep(2)
    raise SystemExit(
        "Grafana counters are stale. Check Prometheus targets and make logs."
    )


if __name__ == "__main__":
    main()

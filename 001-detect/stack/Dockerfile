FROM ghcr.io/astral-sh/uv:0.13.9 AS uv
FROM python:3.12-slim-bookworm
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1 MLFLOW_ENABLE_TELEMETRY=false
COPY pyproject.toml uv.lock ./
RUN --mount=type=secret,id=ca_bundle if [ -f /run/secrets/ca_bundle ]; then export SSL_CERT_FILE=/run/secrets/ca_bundle; fi; uv sync --locked --no-dev --group monitor --no-install-project --no-cache
COPY 002-act/src 002-act/src
RUN --mount=type=secret,id=ca_bundle if [ -f /run/secrets/ca_bundle ]; then export SSL_CERT_FILE=/run/secrets/ca_bundle; fi; uv sync --locked --no-dev --group monitor --no-cache
COPY data/manifests data/manifests
COPY 002-act/configs 002-act/configs
COPY 001-detect/*.py 001-detect/dashboard.html 001-detect/
COPY scripts/model.sha256 scripts/model.sha256

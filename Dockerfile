# Build Python dependencies separately so compilers and headers stay out of runtime.
FROM python:3.12-slim-bookworm AS python-builder

ENV PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1 \
    VIRTUAL_ENV=/opt/venv

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

RUN python -m venv "$VIRTUAL_ENV"
ENV PATH="$VIRTUAL_ENV/bin:$PATH"
WORKDIR /build
COPY requirements.txt ./requirements.txt
RUN pip install --upgrade pip setuptools wheel \
    && pip install --no-deps --index-url https://download.pytorch.org/whl/cpu torch torchvision \
    && pip install -r requirements.txt

FROM python:3.12-slim-bookworm AS runtime

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    VIRTUAL_ENV=/opt/venv \
    PATH="/opt/venv/bin:$PATH" \
    ENVIRONMENT=production \
    DATA_DIR=/app/data \
    JOB_STORAGE_PATH=/app/data/jobs \
    WEIGHTS_DIR=/app/weights \
    BIT_WEIGHTS_PATH=/app/models/BIT_LEVIR_model.onnx

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    libgl1 \
    libglib2.0-0 \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --system satquery \
    && useradd --system --gid satquery --home-dir /app satquery

WORKDIR /app
COPY --from=python-builder /opt/venv /opt/venv
COPY --chown=satquery:satquery backend ./backend
COPY --chown=satquery:satquery src ./src
COPY --chown=satquery:satquery models ./models
COPY --chown=satquery:satquery migrations ./migrations
COPY --chown=satquery:satquery alembic.ini ./alembic.ini
COPY --chown=satquery:satquery backend/entrypoint.sh ./entrypoint.sh
RUN mkdir -p /app/data/jobs /app/weights /app/models /app/logs \
    && chmod 0755 /app/entrypoint.sh \
    && chown -R satquery:satquery /app/data /app/weights /app/models /app/logs

USER satquery
EXPOSE 8000
ENTRYPOINT ["/app/entrypoint.sh"]

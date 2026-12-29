#!/bin/sh
set -eu

python - <<'PY'
import os
import time

from sqlalchemy import create_engine, text

database_url = os.environ.get("DATABASE_URL")
if not database_url:
    from backend.config import settings

    database_url = settings.DATABASE_URL

engine = create_engine(database_url, pool_pre_ping=True)
for attempt in range(60):
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        print("PostgreSQL is ready", flush=True)
        break
    except Exception as exc:
        if attempt == 59:
            raise RuntimeError("PostgreSQL did not become ready within 120 seconds") from exc
        time.sleep(2)
engine.dispose()
PY

alembic upgrade head
exec uvicorn backend.main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --workers "${UVICORN_WORKERS:-1}"

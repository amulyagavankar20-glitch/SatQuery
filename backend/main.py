from typing import Any
from contextlib import asynccontextmanager
from pathlib import Path
from collections import deque
import time

from fastapi import FastAPI
from fastapi import Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from backend.api import jobs
from backend.api.v1 import auth
from backend.config import settings
from backend.middleware.request_tracking import RequestTrackingMiddleware
from backend.services.model_slotting import model_slot_registry
from backend.logger import logging


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize storage and startup dependencies before serving requests."""
    settings.full_data_dir.mkdir(parents=True, exist_ok=True)
    settings.full_job_storage_dir.mkdir(parents=True, exist_ok=True)
    settings.full_weights_dir.mkdir(parents=True, exist_ok=True)

    try:
        from alembic import command
        from alembic.config import Config

        command.upgrade(Config("alembic.ini"), "head")
        logging.info("[Startup] Alembic schema upgrade completed")
    except Exception as exc:
        logging.warning("[Startup] Alembic upgrade unavailable: %s", exc)

    try:
        from backend.database import SessionLocal
        from backend.services.tool_catalog import seed_tool_registry

        db = SessionLocal()
        try:
            changed = seed_tool_registry(db)
            logging.info("[Startup] Seeded tool registry (updated: %s)", changed or "none")
        finally:
            db.close()
    except Exception as exc:
        logging.error("[Startup] Failed to seed tool registry: %s", exc, exc_info=True)

    yield

app = FastAPI(
    title="SatQuery AI API",
    description="SatQuery AI Backend for Agentic Orchestration",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(RequestTrackingMiddleware)

_rate_windows: dict[tuple[str, str], deque[float]] = {}


@app.middleware("http")
async def rate_limit_requests(request: Request, call_next):
    client = request.client.host if request.client else "unknown"
    path = request.url.path
    if path == "/ingest":
        try:
            declared_size = int(request.headers.get("content-length", "0"))
        except ValueError:
            declared_size = 0
        if declared_size > settings.MAX_UPLOAD_TOTAL_BYTES + 1024 * 1024:
            return JSONResponse(status_code=413, content={"detail": "Upload request exceeds the configured size limit."})
    if path.startswith("/api/v1/auth/"):
        bucket, limit = "auth", 10
    elif path == "/ingest":
        bucket, limit = "ingest", 5
    elif path == "/run":
        bucket, limit = "run", 20
    else:
        bucket, limit = "general", settings.RATE_LIMIT_REQUESTS
    now = time.monotonic()
    key = (client, bucket)
    window = _rate_windows.setdefault(key, deque())
    cutoff = now - settings.RATE_LIMIT_WINDOW_SECONDS
    while window and window[0] <= cutoff:
        window.popleft()
    if len(window) >= limit:
        retry_after = max(1, int(settings.RATE_LIMIT_WINDOW_SECONDS - (now - window[0])))
        return JSONResponse(
            status_code=429,
            content={"detail": "Rate limit exceeded. Retry after the current window."},
            headers={"Retry-After": str(retry_after)},
        )
    window.append(now)
    return await call_next(request)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(jobs.router)
app.include_router(auth.router)


@app.get("/health")
def health_check() -> dict[str, Any]:
    openrouter_status = "configured" if settings.OPENROUTER_API_KEY else "missing_key"

    postgres: dict[str, Any] = {"status": "unreachable"}
    try:
        from backend.database import check_db_connection
        postgres = check_db_connection()
    except (ImportError, SQLAlchemyError, Exception) as exc:
        postgres = {"status": "unreachable", "error": str(exc)}

    slots = model_slot_registry.get_slot_statuses()
    all_ready = any(s.status == "ready" for s in slots)
    slot_statuses = {s.slot_id: s.status for s in slots}

    bit_path = Path(settings.BIT_WEIGHTS_PATH) if settings.BIT_WEIGHTS_PATH else Path("models/BIT_LEVIR_model.onnx")
    if not bit_path.is_absolute():
        bit_path = settings.BASE_DIR / bit_path
    specialists = {
        "bit": {
            "configured_path": str(bit_path),
            "ready": bit_path.is_file(),
            "external_data_ready": (bit_path.with_suffix(bit_path.suffix + ".data")).is_file(),
        },
    }

    return {
        "status": "ok",
        "router_model": settings.VLM_MODEL,
        "vlm_model": settings.VLM_MODEL,
        "vlm_provider": settings.VLM_PROVIDER,
        "openrouter": openrouter_status,
        "talking_vlm": settings.TALKING_VLM_MODEL,
        "postgres": postgres,
        "model_slots_count": len(slots),
        "slotted_ready": all_ready,
        "model_slots": slot_statuses,
        "specialists": specialists,
    }


@app.get("/models")
def list_models() -> dict[str, Any]:
    slots = model_slot_registry.get_slot_statuses()
    router_ready = bool(settings.OPENROUTER_API_KEY) or any(
        s.slot_id == "router" and s.status == "ready" for s in slots
    )

    return {
        "router_model": settings.VLM_MODEL,
        "router_ready": router_ready,
        "vlm_model": settings.VLM_MODEL,
        "vlm_provider": settings.VLM_PROVIDER,
        "openrouter_configured": bool(settings.OPENROUTER_API_KEY),
        "talking_vlm": settings.TALKING_VLM_MODEL,
        "talking_vlm_backend": settings.TALKING_VLM_BACKEND,
        "model_slots": [s.model_dump() for s in slots],
    }

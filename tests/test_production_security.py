from io import BytesIO
from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from starlette.datastructures import UploadFile

from backend.api.jobs import verify_job_access
from backend.config import Settings
from backend.exceptions import UploadLimitError
from backend.main import app, _rate_windows
from backend.services.ingest import _safe_filename, _save_uploads
from backend.session import SessionContext, _ACTIVE_SESSIONS


def test_production_settings_reject_missing_or_short_jwt_secret():
    with pytest.raises(ValueError, match="JWT_SECRET_KEY"):
        Settings(ENVIRONMENT="production", JWT_SECRET_KEY=None)
    with pytest.raises(ValueError, match="JWT_SECRET_KEY"):
        Settings(ENVIRONMENT="production", JWT_SECRET_KEY="short")


def test_upload_filename_is_flat_and_unique():
    first = _safe_filename(r"..\..\outside\scene.tif")
    second = _safe_filename(r"..\..\outside\scene.tif")

    assert ".." not in first
    assert "/" not in first and "\\" not in first
    assert first.endswith("_scene.tif")
    assert first != second


def test_upload_byte_limit_is_enforced_before_raster_decode(tmp_path, monkeypatch):
    from backend.services import ingest

    monkeypatch.setattr(ingest.settings, "MAX_UPLOAD_FILE_BYTES", 2)
    upload = UploadFile(filename="scene.tif", file=BytesIO(b"123"))

    with pytest.raises(UploadLimitError, match="file limit"):
        _save_uploads([upload], tmp_path)

    assert list(tmp_path.iterdir()) == []


def test_job_owner_check_rejects_another_users_live_job():
    job_id = str(uuid4())
    owner_id = uuid4()
    caller_id = uuid4()
    session = SessionContext(session_id=str(uuid4()), job_id=job_id)
    session.metadata["owner_id"] = str(owner_id)
    _ACTIVE_SESSIONS[session.session_id] = session
    try:
        with pytest.raises(HTTPException) as error:
            verify_job_access(job_id, SimpleNamespace(id=caller_id))
        assert error.value.status_code == 404
    finally:
        _ACTIVE_SESSIONS.pop(session.session_id, None)


def test_rate_limit_returns_429(monkeypatch):
    from backend import main

    _rate_windows.clear()
    monkeypatch.setattr(main.settings, "RATE_LIMIT_REQUESTS", 1)
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
        response = client.get("/health")
        assert response.status_code == 429
        assert response.headers.get("retry-after")
    _rate_windows.clear()


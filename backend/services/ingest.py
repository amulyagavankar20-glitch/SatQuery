"""Ingest GeoTIFF uploads into job storage, classify, and persist assets."""

from __future__ import annotations

import uuid
import shutil
from datetime import timezone
from pathlib import Path
from typing import Any

from fastapi import UploadFile

from backend.schemas import InputClassification
from backend.services.input_classifier import InputClassifier
from backend.session import SessionContext, create_session
from backend.utils import ALLOWED_RASTER_EXTENSIONS, create_job_directory, validate_file_extension
from backend.exceptions import UnsupportedFormatError, UploadLimitError
from backend.config import settings


def _safe_filename(name: str) -> str:
    stem = _display_filename(name)
    return f"{uuid.uuid4().hex[:10]}_{stem}" if stem else f"scene_{uuid.uuid4().hex[:8]}.tif"


def _display_filename(name: str) -> str:
    return Path(name.replace("\\", "/")).name.replace("\x00", "_")[:255]


def _save_uploads(files: list[UploadFile], raw_dir: Path) -> list[Path]:
    if len(files) > settings.MAX_UPLOAD_FILES:
        raise UploadLimitError(f"At most {settings.MAX_UPLOAD_FILES} files may be uploaded per job.")
    saved_paths: list[Path] = []
    total_bytes = 0
    try:
        for upload in files:
            filename = _safe_filename(upload.filename or "scene.tif")
            if not validate_file_extension(filename, ALLOWED_RASTER_EXTENSIONS):
                raise UnsupportedFormatError(
                    f"Unsupported raster extension for '{Path(upload.filename or filename).name}'. Use TIFF, PNG, or JPEG."
                )
            dest = raw_dir / filename
            saved_paths.append(dest)
            file_bytes = 0
            with dest.open("wb") as output:
                while chunk := upload.file.read(1024 * 1024):
                    file_bytes += len(chunk)
                    total_bytes += len(chunk)
                    if file_bytes > settings.MAX_UPLOAD_FILE_BYTES:
                        raise UploadLimitError(
                            f"'{Path(upload.filename or filename).name}' exceeds the {settings.MAX_UPLOAD_FILE_BYTES}-byte file limit."
                        )
                    if total_bytes > settings.MAX_UPLOAD_TOTAL_BYTES:
                        raise UploadLimitError(
                            f"Uploads exceed the {settings.MAX_UPLOAD_TOTAL_BYTES}-byte total limit."
                        )
                    output.write(chunk)
            if file_bytes == 0:
                raise UnsupportedFormatError(f"'{Path(upload.filename or filename).name}' is empty.")
            try:
                if dest.suffix.lower() in {".png", ".jpg", ".jpeg"}:
                    from PIL import Image
                    with Image.open(dest) as image:
                        image.verify()
                else:
                    import rasterio
                    with rasterio.open(dest):
                        pass
            except Exception as exc:
                raise UnsupportedFormatError(
                    f"'{Path(upload.filename or filename).name}' is not a readable raster image."
                ) from exc
        return saved_paths
    except Exception:
        for path in saved_paths:
            path.unlink(missing_ok=True)
        raise


def ingest_rasters(
    files: list[UploadFile],
    *,
    query: str = "",
    sensor: str | None = None,
) -> tuple[SessionContext, InputClassification, list[dict[str, Any]]]:
    if not files:
        raise UnsupportedFormatError("No raster files were uploaded.")

    job_id = uuid.uuid4()
    session_id = uuid.uuid4()
    dirs = create_job_directory(job_id)
    raw_dir = dirs["raw"]

    try:
        saved_paths = _save_uploads(files, raw_dir)
    except Exception:
        shutil.rmtree(dirs["root"], ignore_errors=True)
        raise

    from backend.services.job_view import generate_raster_preview_png
    processed_dir = dirs["processed"]
    for path in saved_paths:
        preview_png = processed_dir / f"composite_preview_{path.stem}.png"
        generate_raster_preview_png(path, preview_png)
        default_composite = processed_dir / "composite.png"
        if not default_composite.is_file() and preview_png.is_file():
            try:
                from PIL import Image
                Image.open(preview_png).save(default_composite)
            except Exception as exc:
                from backend.logger import logging
                logging.error(
                    "[Ingest] Failed to create composite preview for %s: %s",
                    preview_png,
                    exc,
                    exc_info=True,
                )

    classifier = InputClassifier()
    asset_inputs: list[dict[str, Any]] = []
    for path in saved_paths:
        item: dict[str, Any] = {
            "file_path": str(path.resolve()),
            "filename": path.name,
        }
        if sensor and sensor.strip():
            item["sensor"] = sensor.strip()
        asset_inputs.append(item)
    analysis = classifier.analyzer.analyze_inputs(asset_inputs)
    classification = classifier.classify(asset_inputs, analysis_metadata=analysis)
    analyzed = list(analysis.get("assets") or [])

    for asset, upload in zip(analyzed, files, strict=False):
        asset["filename"] = _display_filename(upload.filename or asset.get("filename") or "scene.tif")

    if sensor and sensor.strip():
        for asset in analyzed:
            asset.setdefault("sensor", sensor.strip())
            tags = dict(asset.get("tags") or {})
            tags.setdefault("SENSOR", sensor.strip())
            asset["tags"] = tags

    for asset in analyzed:
        acquired = asset.get("acquired_at")
        if acquired is not None and getattr(acquired, "tzinfo", None) is None:
            acquired = acquired.replace(tzinfo=timezone.utc)
        if acquired is not None:
            asset["acquired_at"] = acquired.isoformat() if hasattr(acquired, "isoformat") else acquired

    input_class = classification.input_class.value if classification.input_class else ""
    session = create_session(
        session_id=session_id,
        job_id=job_id,
        query=query,
        input_mode=input_class,
        task="UNROUTED",
    )
    session.status = "ingested" if classification.valid else "refused"
    session.classification = classification.model_dump(mode="json")
    session.metadata = {
        "assets": analyzed,
        "input_class": input_class,
        "classification": session.classification,
        "sensor": sensor,
    }
    if classification.spatial_relationship:
        session.pair_fitness = classification.spatial_relationship.model_dump(mode="json")
    if classification.refusal_reason:
        session.errors.append(classification.refusal_reason)

    return session, classification, analyzed

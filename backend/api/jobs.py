import asyncio
import uuid
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response

from backend.agents.graph import run_graph
from backend.exceptions import UnsupportedFormatError, UploadLimitError
from backend.schemas import JobCreate, JobView, RouteRequest, RouteResponse
from backend.services.ingest import ingest_rasters
from backend.services.job_view import (
    footprint_geojson,
    footprint_kml,
    get_job_view,
    resolve_asset_preview_path,
    resolve_composite_path,
    resolve_vv_path,
    resolve_vh_path,
    resolve_overlay_path,
    resolve_tile_path,
    safe_job_file,
)
from backend.services.persistence import create_job_record, persist_assets
from backend.services.router import route_query
from backend.session import create_session, get_session_by_job_id
from backend.api.v1.auth import get_current_user
from backend.database import SessionLocal
from backend.models import Job, User

router = APIRouter()


def verify_job_access(job_id: str, user: User | None = Depends(get_current_user)) -> None:
    """Require the authenticated user to own a job; missing/legacy ownership is private."""
    if user is None:
        return
    session = get_session_by_job_id(job_id)
    if session is not None:
        owner_id = session.metadata.get("owner_id")
        if owner_id and str(owner_id) == str(user.id):
            return
        if owner_id:
            raise HTTPException(status_code=404, detail="Job not found")
    db = SessionLocal()
    try:
        try:
            job_uuid = UUID(job_id)
        except ValueError as exc:
            raise HTTPException(status_code=404, detail="Job not found") from exc
        owner_id = db.query(Job.owner_id).filter(Job.id == job_uuid).scalar()
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Job ownership could not be verified") from exc
    finally:
        db.close()
    if owner_id is None or str(owner_id) != str(user.id):
        raise HTTPException(status_code=404, detail="Job not found")

@router.post("/ingest")
async def ingest_job(
    files: list[UploadFile] = File(..., description="GeoTIFF rasters"),
    query: str = Form(""),
    sensor: str | None = Form(None),
    user: User | None = Depends(get_current_user),
):
    """Save uploaded GeoTIFFs, classify input configuration, persist assets."""
    try:
        session, classification, assets = ingest_rasters(files, query=query, sensor=sensor)
    except UploadLimitError as exc:
        raise HTTPException(status_code=413, detail=str(exc)) from exc
    except UnsupportedFormatError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Ingest failed: {exc}") from exc

    create_job_record(
        job_id=session.job_id,
        session_id=session.session_id,
        query=session.query or "INGESTED",
        input_mode=session.input_mode or "UNKNOWN",
        task=session.task,
        status=session.status,
        owner_id=user.id if user else None,
    )
    if user:
        session.metadata["owner_id"] = str(user.id)
    persist_assets(session.job_id, assets)

    return {
        "job_id": session.job_id,
        "session_id": session.session_id,
        "status": session.status,
        "input_class": session.input_mode,
        "valid": classification.valid,
        "validation_messages": classification.validation_messages,
        "refusal_reason": classification.refusal_reason,
        "assets": [
            {
                "filename": a.get("filename"),
                "modality": a.get("modality"),
                "sensor": a.get("sensor"),
                "width": a.get("width"),
                "height": a.get("height"),
                "crs": a.get("crs"),
                "bounds_wgs84": a.get("bounds_wgs84"),
                "preview_url": f"/jobs/{session.job_id}/artifacts/assets/{idx}",
            }
            for idx, a in enumerate(assets)
        ],
    }


@router.post("/route", response_model=RouteResponse)
async def route_job(request: RouteRequest, user: User | None = Depends(get_current_user)):
    """
    Route the job and return the plan.
    """
    return await route_query(request)


@router.post("/run", status_code=202)
async def run_job(
    job: JobCreate,
    background_tasks: BackgroundTasks,
    user: User | None = Depends(get_current_user),
):
    """
    Create a session and start the LangGraph workflow in the background.
    """
    session = None
    if job.job_id is not None:
        verify_job_access(job.job_id, user)
        session = get_session_by_job_id(job.job_id)
        if session is None:
            raise HTTPException(status_code=404, detail="Ingested job not found. POST /ingest first.")
        session.query = job.query
        if job.input_mode:
            session.input_mode = job.input_mode
        if job.task and job.task != "UNROUTED":
            session.task = job.task
        if job.active_slot:
            session.metadata["active_slot"] = job.active_slot
        if job.mode:
            session.metadata["mode"] = job.mode
        if job.active_filename:
            session.metadata["active_filename"] = job.active_filename
        session.status = "running"
    else:
        if not job.input_mode:
            raise HTTPException(status_code=400, detail="input_mode is required when job_id is omitted.")
        session = create_session(
            session_id=job.session_id,
            job_id=uuid.uuid4(),
            query=job.query,
            input_mode=job.input_mode,
            task=job.task,
        )
        if user:
            session.metadata["owner_id"] = str(user.id)

    create_job_record(
        job_id=session.job_id,
        session_id=session.session_id,
        query=session.query,
        input_mode=session.input_mode,
        task=session.task,
        project_id=job.project_id,
        status="running",
        owner_id=user.id if user else None,
    )

    async def _run() -> None:
        await asyncio.to_thread(run_graph, session.session_id)

    background_tasks.add_task(_run)

    return {"session_id": session.session_id, "job_id": session.job_id, "status": "running"}


@router.get("/jobs/{job_id}", response_model=JobView)
async def get_job(job_id: str, _access: None = Depends(verify_job_access)) -> JobView:
    """Canonical JobView for the Analyze UI (docs/api-spec.md)."""
    view = get_job_view(job_id)
    if view is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return view


@router.api_route("/jobs/{job_id}/artifacts/composite", methods=["GET", "HEAD"])
async def get_composite(job_id: str, slot: str | None = None, index: int = 0, _access: None = Depends(verify_job_access)):
    if get_job_view(job_id) is None:
        raise HTTPException(status_code=404, detail="Job not found")
    idx = 1 if slot == "T2" else index
    path = resolve_asset_preview_path(job_id, idx) if (slot or index > 0) else resolve_composite_path(job_id)
    safe = safe_job_file(job_id, path) if path else None
    if safe is None:
        raise HTTPException(status_code=404, detail="Composite not ready")
    return FileResponse(safe, media_type="image/png")


@router.api_route("/jobs/{job_id}/artifacts/assets/{asset_index}", methods=["GET", "HEAD"])
async def get_asset_preview(job_id: str, asset_index: int = 0, _access: None = Depends(verify_job_access)):
    if get_job_view(job_id) is None:
        raise HTTPException(status_code=404, detail="Job not found")
    path = resolve_asset_preview_path(job_id, asset_index)
    safe = safe_job_file(job_id, path) if path else None
    if safe is None:
        raise HTTPException(status_code=404, detail=f"Asset {asset_index} preview not ready")
    return FileResponse(safe, media_type="image/png")


@router.get("/jobs/{job_id}/artifacts/vv")
async def get_vv_artifact(job_id: str, _access: None = Depends(verify_job_access)):
    if get_job_view(job_id) is None:
        raise HTTPException(status_code=404, detail="Job not found")
    path = resolve_vv_path(job_id)
    safe = safe_job_file(job_id, path) if path else None
    if safe is None:
        raise HTTPException(status_code=404, detail="VV visualization not ready")
    return FileResponse(safe, media_type="image/png")


@router.get("/jobs/{job_id}/artifacts/vh")
async def get_vh_artifact(job_id: str, _access: None = Depends(verify_job_access)):
    if get_job_view(job_id) is None:
        raise HTTPException(status_code=404, detail="Job not found")
    path = resolve_vh_path(job_id)
    safe = safe_job_file(job_id, path) if path else None
    if safe is None:
        raise HTTPException(status_code=404, detail="VH visualization not ready")
    return FileResponse(safe, media_type="image/png")


@router.get("/jobs/{job_id}/artifacts/overlay")
async def get_overlay_artifact(job_id: str, _access: None = Depends(verify_job_access)):
    if get_job_view(job_id) is None:
        raise HTTPException(status_code=404, detail="Job not found")
    path = resolve_overlay_path(job_id)
    safe = safe_job_file(job_id, path) if path else None
    if safe is None:
        raise HTTPException(status_code=404, detail="Overlay not ready")
    return FileResponse(safe, media_type="image/png")


@router.get("/jobs/{job_id}/artifacts/tiles/{index}")
async def get_tile(job_id: str, index: int, _access: None = Depends(verify_job_access)):
    if get_job_view(job_id) is None:
        raise HTTPException(status_code=404, detail="Job not found")
    path = resolve_tile_path(job_id, index)
    safe = safe_job_file(job_id, path) if path else None
    if safe is None:
        raise HTTPException(status_code=404, detail="Tile not found")
    return FileResponse(safe, media_type="image/png", filename=safe.name)


@router.get("/jobs/{job_id}/export.geojson")
async def export_geojson(job_id: str, _access: None = Depends(verify_job_access)):
    geo = footprint_geojson(job_id)
    if geo is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return geo


@router.get("/jobs/{job_id}/export.kml")
async def export_kml(job_id: str, _access: None = Depends(verify_job_access)):
    kml = footprint_kml(job_id)
    if kml is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return Response(content=kml, media_type="application/vnd.google-earth.kml+xml")


@router.get("/jobs/{job_id}/report.pdf")
async def export_pdf(job_id: str, _access: None = Depends(verify_job_access)):
    view = get_job_view(job_id)
    if view is None:
        raise HTTPException(status_code=404, detail="Job not found")
    try:
        from backend.services.pdf_report import generate_job_pdf
        pdf_bytes = generate_job_pdf(view)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f"inline; filename=satquery_report_{job_id}.pdf"},
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to render PDF: {exc}") from exc

# SatQuery AI (SIH26167) — Complete Refactor & Fix Implementation Guide

**For Codex / coding agents**  
**Date:** 2026-12-28  
**Target:** Turn the current broken codebase into a working, deployable, SIH-compliant end-to-end system.  
**Hardware constraint:** 4 GB VRAM GPU  
**VLM policy:** Keep OpenRouter as primary/fallback for synthesis & routing. Do **not** attempt full fine-tuning (data too large, training too slow, previous attempts failed).  
**SIH mandatory requirement:** At least one visual or vision-language component must be adapted using BigEarthNet or similar open remote-sensing data. We satisfy this via **existing RS specialists** (reBEN / BigEarthNet-trained models + Dynamic World / spectral LULC + BIT) and clear documentation — not by training a new VLM from scratch.

---

## 0. High-Level Goal (What “Done” Looks Like)

A working system that:

1. Accepts 1–2 GeoTIFF files + natural language question.
2. Classifies input (SINGLE_OPTICAL / SINGLE_SAR / BI_TEMPORAL / OPTICAL_SAR).
3. Routes intent with constrained VLM (OpenRouter) + deterministic fallback.
4. Runs a **frozen LangGraph** of specialists.
5. Returns a single `JobView` (answer + map evidence + auditable trace).
6. Can be started with `docker compose up` (or local uvicorn + vite) and demonstrates:
   - Single optical LULC / VQA
   - Single SAR scene understanding
   - Bi-temporal change detection
7. Satisfies SIH adaptation clause by using real RS models (reBEN on BigEarthNet lineage, Dynamic World style LULC, BIT change detection) and documenting them clearly.

**Do not** turn this into a pure single-VLM chatbot. The agentic + specialist design is the correct architecture for the problem statement.

---

## 1. What Must Be REMOVED or Isolated (Dead / Conflicting Code)

Remove or clearly quarantine the following. They conflict with the current design and waste time.

### 1.1 Infrastructure & Compose
- **Qdrant** service and any remaining references in `docker-compose.yml`, docs, and code. It is legacy and unused.
- Any Redis / Celery / Kafka remnants (if still present in comments, old imports, or compose).
- Nginx configuration that only proxies API and does not serve the frontend. Either fix it properly later or remove the service until Phase 3.

### 1.2 Naming & Legacy Aliases (Clean Later, but Do Not Expand)
- Keep minimal compatibility aliases (`QwenRouter = VLMRouter`, etc.) only where they prevent immediate breakage.
- Stop adding new “Qwen”, “InternVL”, “GeoChat”, “Ollama” code paths.
- Do **not** resurrect local Ollama or full InternVL loading on 4 GB VRAM as the primary path.

### 1.3 Incomplete / Mock Paths That Swallow Errors
- All bare `pass` statements inside exception handlers across:
  - `backend/agents/tools/lulc.py`
  - `backend/services/bit_service.py`
  - `backend/services/geospatial.py`
  - `backend/services/persistence.py`
  - `backend/services/yolo_specialist.py`
  - graph nodes in `backend/agents/graph.py`
- Replace with proper logging + structured error / `refusal_reason` on `JobView`. Silent failures are unacceptable.

### 1.4 Vestigial Packages
- The almost-empty `src/` package (only logger + empty files). Move logger into `backend/` or make `src` a proper package and stop mixing import styles.
- Duplicate / stub `backend/requirements.txt` (keep only the root `requirements.txt`).

### 1.5 Features Explicitly Out of Scope for MVP
- Full PDF report generation (currently 501) — leave as 501 or remove the endpoint.
- Distributed job queue / multi-worker scaling.
- Fine-tuning pipelines, training scripts, or large dataset downloaders.
- Open-vocabulary grounding / SAM-level instance segmentation (future work).
- Real multi-modal tensor fusion head (keep only co-registration + agreement score).

---

## 2. What Must Be KEPT and Strengthened

These are the correct architectural pieces. Do not rewrite them from scratch.

| Component | Location | Status / Action |
|-----------|----------|-----------------|
| Frozen LangGraph | `backend/agents/graph.py` | Keep structure. Make nodes fail loudly and set refusal reasons. |
| Constrained router | `backend/agents/router.py` + `backend/services/router.py` | Keep VLM (OpenRouter) + deterministic fallback. Standardize naming. |
| Tool selector & capability matrix | `backend/agents/tool_selector.py` | Keep. Ensure matrix matches actual graph paths. |
| JobView contract | `backend/schemas.py` + `backend/services/job_view.py` | Single source of truth for frontend. Keep stable. |
| Ingest + classification | `backend/services/ingest.py`, `input_classifier.py`, preprocessing | Keep and harden. |
| Specialists | `bit_service.py`, LULC tools, SAR tools | Keep. Make weights actually load. |
| Postgres + PostGIS models | `backend/models.py`, migrations | Keep. Run migrations on startup. |
| React ops console | `web/` | Keep. Fix API base / proxy later. |
| API surface | `POST /ingest`, `POST /run`, `GET /jobs/{id}`, artifacts | Keep exactly as specified in `docs/api-spec.md`. |

---

## 3. SIH Adaptation Requirement — How We Satisfy It (No Training)

Because fine-tuning failed and data is too large:

**Claim and implement the following as the mandatory “adapted” components:**

1. **SAR specialist** — reBEN / ResNet50 trained on BigEarthNet (or equivalent public RS checkpoint). This is explicitly BigEarthNet-adapted.
2. **Optical LULC** — Dynamic World style or spectral 9-class pipeline that mirrors RS land-cover taxonomies.
3. **Change detection** — BIT-LEVIR ONNX (remote-sensing change detection specialist).

Document this clearly in README and architecture docs:

> “SatQuery satisfies the SIH remote-sensing adaptation requirement by using specialist vision models trained or designed for Earth-observation data (BigEarthNet-lineage SAR classification, Dynamic-World-style LULC, and BIT change detection). A general-purpose VLM (via OpenRouter) is used only for constrained routing and final evidence synthesis, never as the sole analytical engine.”

Do **not** claim a fully fine-tuned VLM if you did not successfully train one.

On 4 GB VRAM:
- Prefer ONNX / quantized / CPU-friendly paths for specialists.
- OpenRouter handles the heavy language / synthesis side so the GPU is free for vision specialists.

---

## 4. Implementation Order (Strict — Follow This Sequence)

### Phase 0 — Make the Process Boot and Survive (Highest Priority)

**Goal:** `uvicorn backend.main:app` starts, `/health` returns useful status, ingest creates a job on disk + Postgres record.

#### 0.1 Package & Import Hygiene
- Move or properly package the logger currently in `src/logger.py`.
- Ensure all imports use a consistent root (`backend.` preferred).
- Fix any `from src.logger import logging` breakage under normal PYTHONPATH.

#### 0.2 Storage Directories
- Create (or ensure entrypoint creates) `data/` and `data/jobs/`.
- Create `weights/` (even if empty at first).
- Update `.env.example` and config defaults so paths resolve relative to project root.

#### 0.3 BIT Model Path Fix (Critical Bug)
- Current default: `models/BIT_LEVIR_model.onnx`
- Actual files live in `Models/BIT_LEVIR_model.onnx` + `.data` (capital M).
- On Linux this fails silently or with load error.
- **Action:** Normalize to one consistent path (prefer lowercase `models/`), move or symlink the files, update `BIT_WEIGHTS_PATH` in config and `.env.example`, and make `bit_service.py` report a clear error if the file is missing.

#### 0.4 Startup & Health
- Replace deprecated `@app.on_event("startup")` with a proper `lifespan` context manager.
- On startup: run Alembic upgrade (or at least check schema), seed tool registry, report model-slot status.
- `/health` must truthfully report: Postgres status, OpenRouter key presence, which specialist weights are present/ready.

#### 0.5 Minimal Ingest Path
- `POST /ingest` must write files under `data/jobs/{job_id}/raw/`, classify input, create session + job record, return a valid ingest response even if later specialists are not ready.

**Exit criteria for Phase 0:**  
You can start the API, hit `/health`, upload a GeoTIFF, and receive a `job_id` with status `ingested`.

---

### Phase 1 — Make Specialists Actually Run

**Goal:** At least two full happy paths work end-to-end with real (or clearly documented fallback) specialist output.

#### 1.1 Weight Management
- Document exact required files and where they must live.
- Provide or improve the existing fetch scripts (`backend/scripts/fetch_*.py`) so a developer can obtain:
  - BIT ONNX + external data
  - reBEN / BEN-S1 weights (if public)
  - Dynamic World or equivalent LULC weights (if used)
- If a weight is missing, the corresponding tool must set a clear `refusal_reason` or degrade to a documented heuristic **and log loudly**. Never return empty results silently.

#### 1.2 BIT Change Detection Path
- Fix loading, large-scene tiling if present, mask post-processing, and GeoJSON vectorization.
- Graph path: bi-temporal → preprocess/align → `bit_cd` → vectorize → evidence fusion → report.

#### 1.3 Optical LULC Path
- Ensure `lulc_map` (or equivalent tool) produces a usable class map / statistics.
- Prefer real Dynamic World weights if available; otherwise a clean spectral fallback is acceptable for MVP provided it is documented.

#### 1.4 SAR Path
- Load reBEN / BigEarthNet-style classifier when weights exist.
- Produce scene tags + basic backscatter evidence.

#### 1.5 Error Handling Everywhere
- Replace every bare `pass` in specialist and graph code with:
  - `logging.error(...)`
  - structured failure that flows into `JobView.refusal_reason` or `status = "failed"`.

**Exit criteria for Phase 1:**  
- Single optical + “What land-cover classes are present?” returns a non-empty answer + overlay.  
- Two optical images + “What changed?” returns a change mask / polygons + answer.

---

### Phase 2 — Router, Graph Discipline & SIH Compliance

#### 2.1 Router Standardization
- Keep OpenRouter as the primary intent classifier.
- Keep the deterministic keyword / rule fallback for when the API key is missing or the call fails.
- Remove or freeze any remaining Qwen/Ollama-specific logic.
- Ensure the router **never invents tools** outside the closed capability matrix.

#### 2.2 Frozen Graph Enforcement
- Unsupported (input_class, task) combinations must refuse with a clear reason.
- No free-form tool invention.
- Evidence fusion and final reasoner must only synthesize from actual specialist outputs.

#### 2.3 Final Synthesis (Talking Path)
- Prefer OpenRouter for the final grounded answer (fits 4 GB VRAM constraint).
- Local contextual fallback may remain as last resort but must be clearly labelled as heuristic.
- The final answer must reference the specialist evidence (classes, change area, SAR tags, etc.).

#### 2.4 Documentation of Adaptation
- Update README, architecture docs, and NOTICE to state exactly how the SIH adaptation requirement is met (specialist models on BigEarthNet-lineage data).
- Remove claims of successful full VLM fine-tuning if they are not true.

**Exit criteria for Phase 2:**  
All four input classes have defined, tested paths (or clean refusals). Router + graph never hallucinate tools. Adaptation claim is honest and documented.

---

### Phase 3 — Deployment & Frontend Integration

#### 3.1 Docker
- Multi-stage Dockerfile (builder + slim runtime).
- Remove Qdrant.
- Production command: no `--reload`.
- Entrypoint: wait for Postgres → alembic upgrade → start uvicorn with reasonable workers.
- Create `data/` and `weights/` volumes.
- Secrets via environment / Docker secrets, never default passwords in production compose.

#### 3.2 Frontend
- Fix API base URL (env variable + Vite proxy for local dev).
- Ensure Zod schemas stay in lockstep with backend `JobView`.
- Build static assets and serve them (either via Nginx or a simple static server).

#### 3.3 Nginx (if kept)
- Serve frontend static files.
- Proxy `/api` or the FastAPI routes to the backend.
- Proper `client_max_body_size` for GeoTIFFs.

#### 3.4 Final Cleanup
- Align all docs with the actual running system.
- Remove dead code, unused scripts, and contradictory architecture statements.
- Add a short “How we satisfy SIH26167” section in the README.

**Exit criteria for Phase 3:**  
`docker compose up` brings up a usable system. A reviewer can upload sample GeoTIFFs, ask questions, and see grounded answers + map evidence.

---

## 5. Concrete File-Level Guidance (Where to Touch)

| Concern | Primary files |
|---------|---------------|
| Config & paths | `backend/config.py`, `.env.example` |
| BIT loading | `backend/services/bit_service.py` |
| LULC | `backend/agents/tools/lulc.py`, related dynamic_world helpers |
| SAR | `backend/services/sar_*.py`, `backend/agents/tools/sar_map.py` |
| Router | `backend/agents/router.py`, `backend/services/router.py` |
| Graph | `backend/agents/graph.py` |
| Job assembly | `backend/services/job_view.py`, `backend/schemas.py` |
| Startup | `backend/main.py` |
| Persistence | `backend/services/persistence.py`, `backend/models.py`, `migrations/` |
| Logger / imports | `src/logger.py` → move or fix |
| Compose / Docker | `docker-compose.yml`, `Dockerfile`, `nginx/` |
| Frontend API | `web/src/lib/api.ts`, `vite.config.ts` |
| Docs | `README.md`, `docs/api-spec.md`, architecture docs, NOTICE |

---

## 6. What Codex Must NOT Do

- Do not start a new fine-tuning run or download multi-GB training datasets.
- Do not replace the agentic graph with a single end-to-end VLM.
- Do not re-introduce Redis, Celery, Qdrant, or WebSockets.
- Do not leave bare `pass` in error paths.
- Do not change the public API contract (`JobView`, `/ingest`, `/run`, `/jobs/{id}`) without updating the frontend Zod schemas in the same change.
- Do not claim “fully fine-tuned VLM” in docs if no successful training artifact exists.

---

## 7. Suggested First Codex Task (Copy-Paste Ready)

```text
Phase 0 only.

1. Fix logger / import layout so `uvicorn backend.main:app` starts cleanly.
2. Normalize BIT model path (Models/ vs models/) and make bit_service report clear errors when weights are missing.
3. Ensure data/ and weights/ directories are created.
4. Switch startup to lifespan, seed tool registry, make /health truthful.
5. Confirm POST /ingest creates a job record + disk layout and returns a valid response.

Do not touch specialists beyond path fixes. Do not touch frontend or Docker yet.
After these changes, the API must start and accept an ingest without crashing.
```

---

## 8. Success Checklist (Final Acceptance)

- [ ] API starts without import or path errors.
- [ ] `/health` correctly reports Postgres, OpenRouter, and specialist readiness.
- [ ] Ingest of optical and SAR GeoTIFFs works.
- [ ] At least one optical LULC/VQA path returns real evidence.
- [ ] Bi-temporal change detection path returns mask/polygons + answer.
- [ ] Unsupported combinations refuse with clear reason.
- [ ] No silent exception swallowing.
- [ ] OpenRouter used for routing/synthesis; specialists used for actual RS analysis.
- [ ] README and architecture docs honestly describe the SIH adaptation approach (specialists on BigEarthNet-lineage models).
- [ ] System can be demonstrated end-to-end on 4 GB VRAM + OpenRouter key.

---

**End of guide.**  
Follow the phases in order. Do not skip Phase 0.  
This plan produces a working, honest, SIH-compliant SatQuery without requiring successful large-scale VLM fine-tuning.
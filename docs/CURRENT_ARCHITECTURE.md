# Current Architecture

This document describes the implementation in this repository. Older proposal
material in `SatQuery_AI_System_Architecture.md` is not the runtime contract.

## Request and control flow

1. `POST /ingest` stores GeoTIFFs under `data/jobs/{job_id}/raw/`, classifies
   the available input as `SINGLE_OPTICAL`, `SINGLE_SAR`, `BI_TEMPORAL`, or
   `OPTICAL_SAR`, and persists the ingest metadata.
2. `POST /run` starts the compiled LangGraph. The OpenRouter intent router
   receives the question and manifest as text. If OpenRouter is missing or
   unavailable, deterministic rules classify the intent.
3. `ToolSelector` validates the `(input_class, task)` pair against the static
   capability matrix and derives the executable sequence. Model-proposed tool
   IDs are discarded and replaced with this sequence. A database registry can
   additionally disable or reject a capability.
4. Conditional graph edges dispatch only the selected specialist branch.
   Unsupported combinations enter the refusal path with a reason.
5. Evidence fusion keeps outputs from selected tools. Final synthesis receives
   successful specialist outputs only. If no selected specialist produced
   evidence, the graph fails the run instead of generating an answer from the
   question or imagery alone.
6. The result is persisted and exposed through the `JobView` API contract.

## Supported paths

| Input class | Supported tasks | Specialist branch |
|---|---|---|
| `SINGLE_OPTICAL` | single VQA, captioning, grounding | `lulc_map` |
| `SINGLE_SAR` | single VQA, captioning, grounding | `sar_map` |
| `BI_TEMPORAL` | change detection, change VQA | align → BIT change detection → vectorize |
| `OPTICAL_SAR` | optical/SAR analysis | co-register → fusion → agreement |

Other combinations are refused by the capability selector. For a multi-asset
session, ordinary single-scene tasks use the active asset's modality.

## Model roles and evidence

- **Intent router:** configured OpenRouter VLM; text and manifest only. It
  cannot select tools. Deterministic keyword rules are the fallback.
- **Final reasoner:** configured OpenRouter VLM receives the query and actual
  successful specialist evidence. Its deterministic local fallback is marked
  `deterministic_fallback` in provenance and formats the specialist output.
- **SAR:** dual-pol backscatter analysis; optional reBEN ResNet50 checkpoint
  trained on Sentinel-1 BigEarthNet v2 for scene tags. Missing checkpoint
  status must remain visible in health/readiness and specialist output.
- **Optical:** spectral nine-class land-cover mapping. BigEarthNet-19 names
  derived from class fractions are a taxonomy mapping, not BigEarthNet model
  output and not a Dynamic World model claim.
- **Bi-temporal optical:** BIT-LEVIR ONNX change detection when the model and
  external data are installed.
- **Optical/SAR:** deterministic co-registration and agreement/fusion metrics;
  this is not a learned tensor-fusion model.

No successful full VLM fine-tuning is claimed. The remote-sensing adaptation
approach uses these specialist models and methods, with BigEarthNet lineage
specifically provided by the optional reBEN Sentinel-1 checkpoint.

## Capability discipline

`backend/agents/tool_selector.py` owns the closed task/input compatibility
matrix and locked task-to-tool sequences. `backend/agents/router.py` validates
the intent schema and projects the sequence into the route response. The graph
revalidates the input/task pair before preprocessing. Router `tools` are
descriptive output only; they are never executed directly.

## Persistence and deployment boundary

PostgreSQL/PostGIS stores job metadata, traces, tool runs, and spatial outputs.
Raster files and generated artifacts stay under `data/jobs/`. The application
is currently a single FastAPI process with an in-process session context; this
architecture does not claim distributed execution or durable in-flight jobs.

Docker Compose runs PostGIS, the FastAPI image, and an Nginx frontend image.
The backend entrypoint waits for Postgres, applies Alembic migrations, then
starts Uvicorn with one worker so in-process sessions remain visible to
background runs and polling requests. Nginx serves the built React application
and proxies the API routes. Job data and specialist weights are persistent
mounts; BIT model files are mounted from `Models/` into the container's
lowercase `/app/models` path.

See `docs/api-spec.md` for the public HTTP contract.

<div align="center">

<img src="./web/public/favicon.svg" alt="SatQuery mark" width="88" height="88" />

<br/>

<!-- Animated typewriter — teal to match SatQuery primary #5E8F8A -->
<p align="center">
  <img
    src="https://readme-typing-svg.demolab.com?font=IBM+Plex+Sans&weight=500&size=28&duration=2800&pause=1000&color=5E8F8A&center=true&vCenter=true&multiline=false&width=920&height=48&lines=SatQuery+AI;SIH26167+Satellite+Query+Agent;OpenRouter+routes.+Specialists+analyse.+GIS+grounds.;Cartosat.+RISAT.+Ask+the+scene.;The+agent+decides+WHAT.+Specialists+analyse."
    alt="SatQuery typing animation"
  />
</p>

### Natural-language analysis for ISRO Earth-observation rasters

*OpenRouter intent router and grounded reasoner · frozen LangGraph DAG · remote-sensing specialists · PostGIS evidence · Analyze ops console*

<br/>

[**API Spec**](./docs/api-spec.md)
&nbsp;·&nbsp;
[**Current Architecture**](./docs/CURRENT_ARCHITECTURE.md)
&nbsp;·&nbsp;
[**Docs**](./docs/README.md)
&nbsp;·&nbsp;
[**Contributing**](./CONTRIBUTING.md)
&nbsp;·&nbsp;
[**Security**](./SECURITY.md)
&nbsp;·&nbsp;
[**License**](./LICENSE)

<br/>

<!-- Stack -->
<p>
  <img src="https://img.shields.io/badge/FastAPI-0.139-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/LangGraph-0.2-1C3C3C?style=for-the-badge" alt="LangGraph" />
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/OpenRouter-constrained_VLM-5E8F8A?style=for-the-badge" alt="OpenRouter constrained VLM" />
</p>

<!-- Frontend & GIS -->
<p>
  <img src="https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=black" alt="React" />
  <img src="https://img.shields.io/badge/Vite-8-646CFF?style=for-the-badge&logo=vite&logoColor=white" alt="Vite" />
  <img src="https://img.shields.io/badge/TypeScript-5.9-3178C6?style=for-the-badge&logo=typescript&logoColor=white" alt="TypeScript" />
  <img src="https://img.shields.io/badge/Tailwind_CSS-4-38BDF8?style=for-the-badge&logo=tailwindcss&logoColor=white" alt="Tailwind CSS" />
  <img src="https://img.shields.io/badge/MapLibre-5-5E8F8A?style=for-the-badge" alt="MapLibre" />
</p>

<!-- Persistence & models -->
<p>
  <img src="https://img.shields.io/badge/PostgreSQL-18-4169E1?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL" />
  <img src="https://img.shields.io/badge/PostGIS-3.6-74B743?style=for-the-badge" alt="PostGIS" />
  <img src="https://img.shields.io/badge/BigEarthNet-lineage-284B63?style=for-the-badge" alt="BigEarthNet lineage specialist" />
  <img src="https://img.shields.io/badge/uv-venv-DE5FE9?style=for-the-badge" alt="uv" />
</p>

<!-- Meta -->
<p>
  <img src="https://img.shields.io/badge/version-1.0.0-5E8F8A?style=for-the-badge" alt="Version 1.0.0" />
  <img src="https://img.shields.io/badge/License-MIT-8B959E?style=for-the-badge" alt="License" />
  <img src="https://img.shields.io/badge/SIH-26167-121417?style=for-the-badge" alt="SIH 26167" />
  <img src="https://img.shields.io/badge/Contract-JobView-5E8F8A?style=for-the-badge" alt="JobView" />
  <img src="https://img.shields.io/badge/No-Redis%20%7C%20Kafka-7f96ad?style=for-the-badge" alt="No Redis Kafka" />
  <img src="https://img.shields.io/github/last-commit/amulyagavankar20-glitch/SatQuery?style=for-the-badge&label=Updated" alt="Last commit" />
  <img src="https://img.shields.io/github/stars/amulyagavankar20-glitch/SatQuery?style=for-the-badge&label=Stars" alt="Stars" />
</p>

<br/>

[![Open Repository](https://img.shields.io/badge/Open-Repository-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/amulyagavankar20-glitch/SatQuery)
[![Read the Spec](https://img.shields.io/badge/Read-API_Spec-0F172A?style=for-the-badge)](./docs/api-spec.md)
[![Contributing](https://img.shields.io/badge/Contributing-Guide-5E8F8A?style=for-the-badge)](./CONTRIBUTING.md)
[![Security](https://img.shields.io/badge/Security-Policy-B4554A?style=for-the-badge)](./SECURITY.md)
</div>

---

> [!IMPORTANT]
> **Architecture locks.** The agent decides WHAT to run. Specialists analyse. GIS says WHERE.
> The text-only intent router uses OpenRouter with deterministic fallback; the frozen LangGraph and capability matrix decide executable tools. **sar_map** can load a reBEN Sentinel-1 BigEarthNet v2 classifier plus backscatter analysis. **lulc_map** uses a nine-class spectral land-cover pipeline; its BigEarthNet names are taxonomy mapping, not a BigEarthNet-trained optical model. **bit_cd** uses BIT-LEVIR ONNX when installed. OpenRouter is preferred for grounded final synthesis. The VLM does not replace specialist analysis.

## How SatQuery addresses SIH26167 remote-sensing adaptation

SatQuery uses remote-sensing specialists and does not claim a newly fine-tuned VLM. The SAR path can load the reBEN ResNet50 checkpoint trained on Sentinel-1 BigEarthNet v2; obtain its weights separately with the documented fetch script. The optical path is a spectral nine-class land-cover classifier whose scene tags map fractions to BigEarthNet-19 names. That mapping is a taxonomy reference, not a trained BigEarthNet model. Bi-temporal optical change analysis uses the BIT-LEVIR ONNX specialist. Specialist outputs provide evidence for OpenRouter synthesis. Optional weights are not bundled, so model-backed readiness depends on installing the documented checkpoint files.

## What this is

SatQuery is an ISRO / DoS software problem statement agent for **SAC analysts**. Drop Cartosat, RISAT, or Sentinel GeoTIFFs, ask a question in English, and get a grounded answer plus spatial evidence — not a generic cloud VLM caption.

| You bring | SatQuery returns |
|---|---|
| One optical scene + query | LULC pixel mapping & scene classification (`lulc_map`) |
| One SAR scene + query | SAR backscatter and, when reBEN weights are installed, 19-class BigEarthNet tagging (`sar_map`) |
| Two dates, same AOI | Change path (`bit_cd` → `vectorize`) |
| Optical + SAR pair | Explicit unavailable result until trained fusion weights and inference are supplied |

Configs the gate accepts: **single optical**, **single SAR**, **bi-temporal pair**, and **co-registered optical + SAR**. The current optical/SAR fusion adapter has no trained implementation and reports unavailable. Formats: GeoTIFF / TIFF for analysis uploads; PNG/JPEG can be previewed where the image path supports it.

## Pipeline

```mermaid
flowchart LR
  U["Analyst<br/>query + GeoTIFF"] --> I["POST /ingest<br/>classify + persist"]
  I --> R["POST /run<br/>LangGraph"]
  R --> Q["Intent Router<br/>JSON route"]
  Q --> G["Frozen DAG<br/>specialists"]
  G --> F["Evidence + honest status<br/>report"]
  F --> J["JobView"]
  J --> UI["Analyze console<br/>poll 2–3s"]
  J --> PG[("Postgres + PostGIS")]
  J --> D[("data/jobs/{id}")]

  style U fill:#121417,stroke:#5e8f8a,color:#e8e4dc
  style Q fill:#121417,stroke:#5e8f8a,color:#e8e4dc
  style J fill:#1a1e22,stroke:#5e8f8a,color:#e8e4dc
  style UI fill:#1a1e22,stroke:#5e8f8a,color:#e8e4dc
```

Live memory is an in-process `dict[session_id → SessionContext]`. When the graph ends, Postgres remembers the job; rasters stay on disk.

```mermaid
flowchart TB
  subgraph live ["FastAPI process — live run"]
    S["sessions[session_id] = SessionContext"]
    LG["LangGraph StateGraph"]
    S --- LG
  end

  subgraph after ["After the run"]
    PG[("PostgreSQL + PostGIS<br/>jobs · assets · traces · footprints")]
    DS["Disk data/jobs/{job_id}/<br/>raw · processed · tiles · masks · vectors"]
  end

  live -->|"persist_run()"| after
```

> [!NOTE]
> Process restart loses in-flight and un-persisted ingest sessions. Re-ingest the raster. Finished jobs live in Postgres. That is intentional for SIH — not a missing Redis.

## Frozen LangGraph

Conditional edges only. The graph never invents tools.

```mermaid
flowchart TD
  IV[input_validator] -->|ok| MP[metadata_parser]
  IV -->|empty query| RF[refusal]
  MP --> PF[pair_fitness_gate]
  PF -->|ok| QR[query_router]
  PF -->|unfit pair| RF
  QR -->|JSON route| TS[tool_selector]
  QR -->|route fail| RF
  TS --> PP[preprocess]

  PP -->|SINGLE_OPTICAL / LULC| LM[lulc_map]
  PP -->|SINGLE_SAR| SM[sar_map]
  PP -->|CHANGE_*| BIT[bit_cd]
  PP -->|OPTICAL_SAR| CR[coregister]
  PP -->|unknown| RF

  LM --> EF[evidence_fusion]
  SM --> EF

  BIT -->|vectorize| VZ[vectorize]
  BIT -->|else| EF
  VZ --> EF

  CR --> FU[fusion_s1s2]
  FU --> AG[agreement]
  AG --> EF

  EF --> AU[audit_logger]
  RF --> AU
  AU --> RG[report_generator]
  RG --> END([END])

  style QR fill:#1a1e22,stroke:#5e8f8a,color:#e8e4dc
  style LM fill:#1a1e22,stroke:#5e8f8a,color:#e8e4dc
  style SM fill:#1a1e22,stroke:#5e8f8a,color:#e8e4dc
  style RF fill:#1a1e22,stroke:#b4554a,color:#e8e4dc
  style EF fill:#1a1e22,stroke:#8b959e,color:#e8e4dc
```

| Role | Specialist / Model | Notes |
|---|---|---|
| Router | OpenRouter VLM / Deterministic Rules | Query + manifest → structured task & tool sequence. |
| SAR Specialist | `sar_map` (optional reBEN ResNet50 + S1 backscatter) | Calibrated dual-pol Sentinel-1 evidence; BigEarthNet tags when checkpoint weights are present. |
| Optical Specialist | `lulc_map` (spectral nine-class pipeline) | Land-cover fractions and overlays; BigEarthNet names are mapped taxonomy labels, not model predictions. |
| Change Specialist | `bit_cd` (BIT-LEVIR ONNX) | Silent pixel change detection vectorized to GeoJSON polygons. |
| Synthesis & Reasoning | `report_generator` (FinalReasoner) | Multi-modal grounded synthesis via OpenRouter VLM without hallucinations. |

## Console

The UI is an **analysis operations console**, not a 3D marketing site. One `JobView` object drives a thread of answers, map evidence, and an auditable trace. Palette: warm-black `#121417`, surfaces `#1A1E22` / `#22282E`, one accent `#5E8F8A`.

```mermaid
sequenceDiagram
  actor Analyst
  participant UI as Console :5173
  participant API as FastAPI :8000
  participant Router as OpenRouter intent router
  participant PG as PostGIS

  Analyst->>UI: drop GeoTIFF + query
  UI->>API: POST /ingest multipart
  API->>PG: assets + footprint
  API-->>UI: job_id, input_class
  UI->>API: POST /run
  API->>Router: route JSON
  Router-->>API: constrained task + capability-matrix tools
  loop every 2–3s while running
    UI->>API: GET /jobs/{id}
    API-->>UI: JobView
  end
  UI->>API: GET artifacts/composite + tiles
  UI->>API: GET export.geojson
```

| Surface | Behaviour |
|---|---|
| Entry | `/` — quiet door; Open console, or a demo card into `/console?scene=` |
| Console | `/console` — thread, scene rail, composer. Bookmarks skip the door |
| Local / mock | Quiet status from `GET /health` — no fake telemetry |
| Question chips | Official queries; insert text, do not auto-send |
| Evidence map | MapLibre inside the assistant turn; layers, fit, cursor, opacity |
| Explore | `/explore` — 2D catalog of packaged scenes; drop a GeoTIFF/PNG to analyse |
| Trace | Collapsed accordion of tool ids after a run |
| Command palette | `Ctrl/⌘ K` |
| Keyboard | `Ctrl+Enter` send · `Ctrl+O` attach · `/` composer · `F` fit · `I` inspect · `?` shortcuts |

Dev URLs: API `http://127.0.0.1:8000` · UI `http://127.0.0.1:5173` (CORS locked to those origins).

## Quick start

> [!TIP]
> Use **`uv`** for the Python venv. On Windows OneDrive workspaces, create it with `--link-mode=copy` so packages that cannot hardlink still install.

### Docker Compose deployment

Copy `.env.example` to `.env` for local development, or run with the Compose development defaults:

```bash
docker compose up --build
```

Open the console at `http://localhost:8080`. Nginx serves the built frontend and proxies API requests to FastAPI. Compose persists Postgres and job data, mounts `weights/` for optional specialist checkpoints, waits for Postgres, applies Alembic migrations, and starts one API worker. `models/` is mounted read-only at `/app/models` for the BIT ONNX model and external data. The API is also published at `http://localhost:8000` for direct use. The development defaults are only for local use. Before deployment, set `ENVIRONMENT=production`, a unique `JWT_SECRET_KEY` of at least 32 characters, strong Postgres credentials, and TLS at the public reverse proxy.

### Local development

Set `OPENROUTER_API_KEY` in `.env` to enable primary intent routing and final synthesis. It may be left blank to use deterministic routing and labeled local synthesis fallbacks. VLM-backed final answers cannot be verified without this credential.

Local PostgreSQL with PostGIS on `5432` is the native development path. To run only the Compose database, its host port defaults to `5433`:

```bash
docker compose up -d postgres
```

Create the role and database, then migrate:

```bash
cp .env.example .env   # set POSTGRES_PASSWORD — never commit .env
# Windows: Copy-Item .env.example .env

uv venv --python 3.12 --link-mode=copy
# Windows: .venv\Scripts\activate
# Unix:    source .venv/bin/activate

uv pip install -r requirements.txt
alembic upgrade head
```

### 3. API

```bash
# Rasterio must see its own PROJ data, not PostGIS proj.db
# PowerShell:
$proj = (Resolve-Path .venv\Lib\site-packages\rasterio\proj_data).Path
$env:PROJ_LIB = $proj
$env:PROJ_DATA = $proj
.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

```bash
# Unix
export PROJ_LIB="$(python -c "import rasterio, pathlib; print(pathlib.Path(rasterio.__file__).parent / 'proj_data')")"
export PROJ_DATA="$PROJ_LIB"
uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

### 4. Console

```bash
cd web
pnpm i && pnpm dev
```

The UI uses relative API paths. Vite proxies `/health`, `/models`, `/ingest`, `/route`, `/run`, `/jobs`, and `/api` to `http://127.0.0.1:8000` by default. Set `SATQUERY_API_PROXY_TARGET` to use another local API host. Set `VITE_API_BASE` only when the UI and API are served from separate origins.

### 5. Smoke the synthetic GeoTIFF fixture

> [!CAUTION]
> On Windows PowerShell, `curl` is `Invoke-WebRequest`. Multipart uploads need **`curl.exe`**. JSON bodies should be built with `ConvertTo-Json -Compress` or `Invoke-RestMethod`, not a hand-split string.

```bash
curl.exe -s http://127.0.0.1:8000/health

curl.exe -F "files=@data/fixtures/synthetic_optical_demo.tif" -F "sensor=Synthetic RGB demo" -F "query=What land-cover classes are visible?" http://127.0.0.1:8000/ingest

# then POST /run with the returned job_id, poll GET /jobs/{id}
```

Fixture: [`data/fixtures/synthetic_optical_demo.tif`](./data/fixtures/synthetic_optical_demo.tif). It is synthetic and demonstrates the upload/UI flow; it is not real satellite imagery or model-accuracy evidence.

```bash
pytest tests/ -q
```

## Persistence

Imagery never enters PostgreSQL as a BLOB.

| Layer | Stores | Does not store |
|---|---|---|
| In-memory `SessionContext` | Live tensors, tool I/O, route, traces in flight | Durable history |
| PostgreSQL + PostGIS | Jobs, asset metadata, footprints, traces, GeoJSON refs | Multi-GB rasters |
| `data/jobs/{job_id}/` | Raw GeoTIFF, processed RGB, tiles, masks, vectors, reports | Query text |

```
projects  1:N  jobs
               ├── assets            bbox via PostGIS Geometry
               ├── tool_runs         → tool_registry
               ├── outputs
               ├── traces
               └── spatial_features  AOI / CHANGE / FOOTPRINT / GROUNDING
```

| Variable | Default | Purpose |
|---|---|---|
| `POSTGRES_USER` / `POSTGRES_PASSWORD` / `POSTGRES_DB` | `satquery` | Role, secret, database |
| `DATABASE_URL` | assembled from `POSTGRES_*` | Optional full URL override |
| `OPENROUTER_API_KEY` | unset | Optional hosted router and final synthesis credential |
| `CORS_ORIGINS` | Vite `5173` | Analyze UI origin list |
| `JOB_STORAGE_PATH` | `data/jobs` | Raster + artifact root |
| `DEFAULT_SRID` | `4326` | WGS84 |
| `JWT_SECRET_KEY` | development-only local default | Required in production; use at least 32 unique characters |
| `MAX_UPLOAD_FILE_BYTES` / `MAX_UPLOAD_TOTAL_BYTES` | 100 MiB / 250 MiB | Per-file and per-request upload ceilings |
| `MAX_UPLOAD_FILES` | `4` | Maximum files in one upload |
| `RATE_LIMIT_REQUESTS` / `RATE_LIMIT_WINDOW_SECONDS` | `120` / `60` | Per-client general API request window; auth, upload, and run have lower limits |

Full field list: [`.env.example`](./.env.example). Schema detail: [`docs/database_architecture.md`](./docs/database_architecture.md).

## HTTP surface

Base URL (dev): `http://127.0.0.1:8000`

| Method | Path | Role |
|---|---|---|
| `GET` | `/health` | API, OpenRouter configuration, Postgres and specialist readiness |
| `GET` | `/models` | Router and specialist readiness |
| `POST` | `/api/v1/auth/register` / `/login` | Create account / establish a session cookie |
| `POST` | `/api/v1/auth/logout` | Clear the session cookie |
| `POST` | `/ingest` | Multipart GeoTIFF → `ingested` |
| `POST` | `/run` | Start the frozen graph → `202 running` |
| `POST` | `/route` | Planner only; Analyze does not need it |
| `GET` | `/jobs/{id}` | **JobView** (live session or Postgres) |
| `GET` | `/jobs/{id}/artifacts/composite` | Processed preview |
| `GET` | `/jobs/{id}/artifacts/tiles/{index}` | 256 px tile PNG |
| `GET` | `/jobs/{id}/export.geojson` | Footprints (later CHANGE / GROUNDING) |
| `GET` | `/jobs/{id}/export.kml` | Same features as KML |
| `GET` | `/jobs/{id}/report.pdf` | **501** until reports exist |

Job status machine: `ingested` → `running` → `completed` | `failed` | `refused`. Poll while `running`; stop on a terminal status.

> [!NOTE]
> JobView never returns local filesystem paths. Artifacts are API URLs (`/jobs/{id}/artifacts/...`). Extra JSON keys are ignored by the UI; missing required keys are a backend bug.

Canonical schema: [`docs/api-spec.md`](./docs/api-spec.md).

## Security and current model limits

Production job creation and job/artifact access require a signed-in account. Job records carry an owner id, and requests for another account's job return 404. Development mode permits unauthenticated local calls. Uploaded files are extension and content checked, stored under generated job-specific names, and bounded by the configured count and byte limits. Rate limits are in-memory per API process; keep the Compose API at one worker or enforce shared limits at the edge when scaling out.

Model availability is explicit. BIT works only when its ONNX model and external data are present. SAR class tags require the separately downloaded reBEN weights; VV/VH scene statistics require two polarization bands. Object detection is unavailable without Ultralytics and a configured EO checkpoint. Optical/SAR fusion and agreement are unavailable because there is no trained fusion implementation. Geographic area calculations require `pyproj`; when unavailable the API returns pixel counts/percentages without square-meter values. These are runtime limitations, not successful empty results.

## Repository map

```
SatQuery/
├── backend/           FastAPI, LangGraph, ingest, JobView
│   ├── agents/        router · frozen graph · tool selector
│   ├── api/           /jobs router
│   └── services/      ingest · persistence · preprocessing
├── web/               Analyze console (Vite + React 19)
├── docs/              architecture · API · database · preprocessing
├── migrations/        Alembic (PostGIS schema)
├── tests/             router, graph paths, JobView, tools
├── .github/           issue + PR templates
├── LICENSE            MIT
└── data/fixtures/     cartosat2s_demo.tif
```

## Docs

Index: [docs/README.md](./docs/README.md).

| Document | What it freezes |
|---|---|
| [System architecture](./docs/SatQuery_AI_System_Architecture.md) | Models, graph, session store, product locks |
| [Analyze API spec](./docs/api-spec.md) | JobView, endpoints, chips, talking VLM id |
| [Database architecture](./docs/database_architecture.md) | ER, PostGIS, disk layout |
| [Input classification](./docs/input_classification_and_preprocessing.md) | Gate, modalities, pair-fitness |
| [Contributing](./CONTRIBUTING.md) | Dev setup, locks, PR checklist |
| [Security](./SECURITY.md) | Private vulnerability reports |
| [Code of conduct](./CODE_OF_CONDUCT.md) | Contributor Covenant 2.1 |
| [NOTICE](./NOTICE) | Model licenses + SIH / ISRO disclaimer |

## License

[MIT](./LICENSE) © 2026 SatQuery contributors. This is a student implementation
of SIH26167 — not an official ISRO / DoS product. Model weights keep their own
licenses; see [NOTICE](./NOTICE).

---

<div align="center">

**SIH26167** · SatQuery AI · the agent decides WHAT · specialists analyse · GIS says WHERE

</div>

# Project Context

SatQuery is an analyst-facing application for querying one or two
remote-sensing GeoTIFFs. It classifies scene configuration, routes query intent
through OpenRouter with deterministic fallback, executes a closed LangGraph
specialist path, and returns a `JobView` with answer, map evidence, and trace.

Runtime architecture and supported paths are maintained in
[Current Architecture](./CURRENT_ARCHITECTURE.md). The core boundary is:

```text
question + raster manifest
  -> constrained intent (OpenRouter or deterministic rules)
  -> capability matrix validates task and input class
  -> frozen graph invokes specialist tools
  -> selected specialist evidence is fused and synthesized
  -> JobView
```

OpenRouter does not execute tools or act as the sole image analyst. Optical
land-cover analysis is a spectral nine-class pipeline. SAR can use an optional
reBEN Sentinel-1 BigEarthNet v2 checkpoint plus backscatter metrics. BIT-LEVIR
ONNX handles bi-temporal optical change detection when weights are installed.
No successful full VLM fine-tuning is claimed.

Operational constraints: raster files stay on disk under `data/jobs/`,
PostgreSQL/PostGIS stores job metadata and spatial outputs, and active sessions
are held in process memory. This is a single-process MVP, not a distributed
queue system.

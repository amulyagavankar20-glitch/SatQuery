# Agent Handoff

This handoff reflects the current implementation. For architecture and
supported paths, see [Current Architecture](./CURRENT_ARCHITECTURE.md).

- OpenRouter is the primary text-only intent router and final evidence
  reasoner. Deterministic rules and heuristic synthesis are labeled fallbacks.
- The router's tool list is replaced by the locked capability-matrix sequence.
  The graph validates task/input compatibility before preprocessing.
- Optical single-scene path: spectral `lulc_map`.
- SAR single-scene path: backscatter analysis and optional reBEN Sentinel-1
  BigEarthNet v2 classification.
- Bi-temporal optical path: align, BIT-LEVIR ONNX, and vectorize.
- Optical/SAR path: co-register, fusion metrics, and agreement.
- Final synthesis consumes successful selected-tool evidence only. No evidence
  means a failed result rather than a generated answer.
- The optical spectral classifier's BigEarthNet label-name mapping is a
  taxonomy reference, not a BigEarthNet-trained optical model.
- Do not claim successful full VLM fine-tuning. Do not reintroduce Ollama,
  Qdrant, Redis, Celery, or free-form tool execution.

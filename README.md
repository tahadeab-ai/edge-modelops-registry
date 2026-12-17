# Edge ModelOps Registry

Centralized, multi-project ModelOps & OTA Model Delivery Registry serving Taha's edge and on-device applications (`silent-exec`, `aravision-ai`, `shelf-pulse-ai`, `yolo11-vision-studio`, `ai-road-damage-detection`).

## Architecture

- **`schemas/manifest.schema.json`**: JSON Schema (Draft 2020-12) defining the strict OTA contract.
- **`registry/sources.yaml`**: Declarative catalog of Hugging Face model repositories, target apps, quantization, and runtime metadata.
- **`scripts/sync_manifest.py`**: Queries the Hugging Face Hub API for exact `hf_revision`, `size_bytes`, and `sha256` without downloading large weights, validates against the schema, and writes `registry/manifest.json` + per-app OTA feeds in `registry/feeds/<app>.json`.
- **`scripts/verify_links.py`**: HTTP `HEAD` smoke test verifying every `download_url` resolves cleanly and matches `size_bytes`.
- **`clients/`**: Lightweight Kotlin (`OtaModelFetcher.kt`) and Python (`fetch_model.py`) reference helpers.

## Raw GitHub OTA Feed URLs

- `silent-exec`: `https://raw.githubusercontent.com/tahadeab-ai/edge-modelops-registry/main/registry/feeds/silent-exec.json`
- `aravision-ai`: `https://raw.githubusercontent.com/tahadeab-ai/edge-modelops-registry/main/registry/feeds/aravision-ai.json`
- `shelf-pulse-ai`: `https://raw.githubusercontent.com/tahadeab-ai/edge-modelops-registry/main/registry/feeds/shelf-pulse-ai.json`
- `yolo11-vision-studio`: `https://raw.githubusercontent.com/tahadeab-ai/edge-modelops-registry/main/registry/feeds/yolo11-vision-studio.json`

## Registered Models

| ID | Family | Format | Target Apps | HF Repo | Status |
|---|---|---|---|---|---|
| `ara-reason-qwen3-1.7b-grpo` | `llm` | `gguf` | `silent-exec` | `tahadhiab/ara-reason-qwen3-1.7b-grpo` | `verified` |
| `aradegdoc-vlm-2b` | `vlm` | `gguf` | `aravision-ai`, `silent-exec` | `tahadhiab/aradegdoc-vlm-gguf` | `verified` |
| `shelf-pulse-ncnn` | `vision` | `ncnn` | `shelf-pulse-ai`, `yolo11-vision-studio` | `tahadhiab/shelf-pulse-ai` | `verified` |

## Adding a New Model

1. Add the model entry to `registry/sources.yaml`.
2. Run `python scripts/sync_manifest.py` to update `registry/manifest.json` and `registry/feeds/*.json`.
3. Run `python scripts/verify_links.py` and `pytest -v`.

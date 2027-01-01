# Edge ModelOps Registry

[![CI](https://github.com/tahadeab-ai/edge-modelops-registry/actions/workflows/ci.yml/badge.svg)](https://github.com/tahadeab-ai/edge-modelops-registry/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![Latest Release](https://img.shields.io/github/v/release/tahadeab-ai/edge-modelops-registry?label=release)](https://github.com/tahadeab-ai/edge-modelops-registry/releases)

Centralized, multi-project ModelOps & OTA Model Delivery Registry serving Taha's edge and on-device AI applications (`silent-exec`, `aravision-ai`, `shelf-pulse-ai`, `yolo11-vision-studio`, `ai-road-damage-detection`, `hasm-decision`).

## Architecture

```mermaid
flowchart LR
    HF["Hugging Face Hub<br/>(LFS SHA-256 & Sizes)"] -->|"sync_manifest.py<br/>verify_links.py"| GHA["GitHub Actions<br/>(CI & OTA Sync)"]
    GHA -->|"Schema-validated"| REG["registry/manifest.json<br/>& registry/feeds/*.json"]
    REG -->|"Raw HTTPS + SHA-256"| CLIENTS["Android (OtaModelFetcher.kt)<br/>Python (fetch_model.py)"]
```

## Verified Model Catalog

| ID | Version | Family | Format | Artifacts & Sizes | Target Apps | HF Repo |
|---|---|---|---|---|---|---|
| `ara-reason-qwen3-1.7b-grpo` | `1.1.0` | `llm` | `gguf` | `Q4_K_M` (1.03 GB), `Q8_0` (1.71 GB) | `silent-exec` | [tahadhiab/ara-reason-qwen3-1.7b-grpo](https://huggingface.co/tahadhiab/ara-reason-qwen3-1.7b-grpo) |
| `aradegdoc-vlm-2b` | `2.1.1` | `vlm` | `gguf` | `Q4_K_M` (1.20 GB), `Q8_0` (1.87 GB), `mmproj` (637.3 MB), `lora` (20.8 MB) | `aravision-ai`, `silent-exec` | [tahadhiab/aradegdoc-vlm-gguf](https://huggingface.co/tahadhiab/aradegdoc-vlm-gguf) |
| `shelf-pulse-ncnn` | `2.4.0` | `vision` | `ncnn` | `model.ncnn.bin` (4.94 MB), `model.ncnn.param` (21.2 KB) | `shelf-pulse-ai`, `yolo11-vision-studio` | [tahadhiab/shelf-pulse-ai](https://huggingface.co/tahadhiab/shelf-pulse-ai) |
| `velopath-road-damage-yolo11` | `1.1.1` | `vision` | `tflite` | `road_damage_yolo11n_float16.tflite` (3.10 MB), `yolo11n_int8.tflite` (3.02 MB) | `ai-road-damage-detection` | [tahadhiab/velopath-road-damage-yolo11](https://huggingface.co/tahadhiab/velopath-road-damage-yolo11) |
| `yolo11-ncnn-mobile-suite` | `1.0.0` | `vision` | `ncnn` | 5 task pairs (Detect / Seg / Pose / Cls / OBB `.bin` + `.param`) | `yolo11-vision-studio` | [tahadhiab/yolo11-ncnn-mobile-suite](https://huggingface.co/tahadhiab/yolo11-ncnn-mobile-suite) |
| `aravision-yolo11n-doc-seg-ncnn` | `1.1.0` | `vision` | `ncnn` | `yolo11n_doc_seg.bin` (5.48 MB), `yolo11n_doc_seg.param` (24.5 KB) | `aravision-ai` | [tahadhiab/aravision-yolo11n-doc-seg-ncnn](https://huggingface.co/tahadhiab/aravision-yolo11n-doc-seg-ncnn) |
| `hasm-decision-mobile` | `1.0.0` | `llm` | `onnx` | `model_fp32.onnx` (520.6 MB), `head_weights.safetensors` (6.76 MB) | `hasm-decision` | [tahadhiab/hasm-decision-mobile](https://huggingface.co/tahadhiab/hasm-decision-mobile) |
| `hasm-decision-core` | `1.0.0` | `llm` | `onnx` | `model_fp32.onnx` (1.20 GB), `head_weights.safetensors` (57.1 MB) | `hasm-decision` | [tahadhiab/hasm-decision-core](https://huggingface.co/tahadhiab/hasm-decision-core) |

## Direct Raw OTA Feed URLs

| App Slug | OTA Feed URL |
|---|---|
| `ai-road-damage-detection` | `https://raw.githubusercontent.com/tahadeab-ai/edge-modelops-registry/main/registry/feeds/ai-road-damage-detection.json` |
| `aravision-ai` | `https://raw.githubusercontent.com/tahadeab-ai/edge-modelops-registry/main/registry/feeds/aravision-ai.json` |
| `hasm-decision` | `https://raw.githubusercontent.com/tahadeab-ai/edge-modelops-registry/main/registry/feeds/hasm-decision.json` |
| `shelf-pulse-ai` | `https://raw.githubusercontent.com/tahadeab-ai/edge-modelops-registry/main/registry/feeds/shelf-pulse-ai.json` |
| `silent-exec` | `https://raw.githubusercontent.com/tahadeab-ai/edge-modelops-registry/main/registry/feeds/silent-exec.json` |
| `yolo11-vision-studio` | `https://raw.githubusercontent.com/tahadeab-ai/edge-modelops-registry/main/registry/feeds/yolo11-vision-studio.json` |

For production clients that require immutable, version-pinned feeds, prefer tagged GitHub Release assets:
`https://github.com/tahadeab-ai/edge-modelops-registry/releases/download/<tag>/<asset>` (for example, `manifest.json`, `manifest.json.sig`, or `<app-slug>.json`).

## Quickstart (Fetch & Verify SHA-256)

```python
import hashlib, json, urllib.request

FEED_URL = "https://raw.githubusercontent.com/tahadeab-ai/edge-modelops-registry/main/registry/feeds/hasm-decision.json"
feed = json.loads(urllib.request.urlopen(FEED_URL).read().decode("utf-8"))
artifact = feed["models"][0]["artifacts"][0]

data = urllib.request.urlopen(artifact["download_url"]).read()
actual_sha = hashlib.sha256(data).hexdigest()
assert actual_sha == artifact["sha256"], f"SHA-256 mismatch: {actual_sha}"
```

Sample feed payload snippet:

```json
{
  "schema_version": "1.0.0",
  "app": "hasm-decision",
  "models": [
    {
      "id": "hasm-decision-mobile",
      "version": "1.0.0",
      "format": "onnx",
      "artifacts": [
        {
          "filename": "model_fp32.onnx",
          "role": "weights",
          "download_url": "https://huggingface.co/tahadhiab/hasm-decision-mobile/resolve/<sha>/model_fp32.onnx",
          "size_bytes": 545925120,
          "sha256": "<64-char-hex>"
        }
      ]
    }
  ]
}
```

## Manifest Signature Verification (Ed25519)

Release workflows optionally sign `registry/manifest.json` with an Ed25519 private key (`MANIFEST_SIGNING_KEY` secret) and publish `manifest.json.sig` as a release asset. Consumers can verify the manifest against the repository's Ed25519 public key:

```bash
python scripts/verify_manifest_signature.py verify \
  --manifest registry/manifest.json \
  --sig registry/manifest.json.sig \
  --pub-file path/to/manifest-public-key.pem \
  --require-signature
```

In `--require-signature` mode, verification fails closed if the signature or public key is missing, malformed, or does not match the manifest bytes.

## How to Add a Model

1. Add the model entry to [`registry/sources.yaml`](registry/sources.yaml).
2. Run `python scripts/sync_manifest.py` to update `registry/manifest.json` and `registry/feeds/*.json`.
3. Run `python scripts/verify_links.py` and `pytest -v`.

## License & Contact

Licensed under the [Apache-2.0 License](LICENSE).  
Maintained by **Taha Dhiab** — `tahadeab60@gmail.com` · [LinkedIn](https://www.linkedin.com/in/taha-dhiab) · [Hugging Face](https://huggingface.co/tahadhiab) · [GitHub](https://github.com/tahadeab-ai)

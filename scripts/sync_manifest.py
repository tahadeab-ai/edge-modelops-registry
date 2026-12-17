"""Sync registry/manifest.json and per-app OTA feeds from registry/sources.yaml."""

from __future__ import annotations

import hashlib
import json
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parents[1]
SOURCES_PATH = ROOT / "registry" / "sources.yaml"
SCHEMA_PATH = ROOT / "schemas" / "manifest.schema.json"
MANIFEST_PATH = ROOT / "registry" / "manifest.json"
FEEDS_DIR = ROOT / "registry" / "feeds"


def fetch_json(url: str) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": "edge-modelops-registry/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "edge-modelops-registry/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def build_manifest(
    sources: dict[str, Any],
    repo_fetcher=fetch_json,
    raw_fetcher=fetch_bytes,
) -> dict[str, Any]:
    models_out: list[dict[str, Any]] = []

    for entry in sources["models"]:
        hf_repo = entry["hf_repo"]
        repo_meta = repo_fetcher(f"https://huggingface.co/api/models/{hf_repo}?blobs=true")
        hf_revision = repo_meta["sha"]
        siblings = {s["rfilename"]: s for s in repo_meta.get("siblings", [])}

        artifacts_out: list[dict[str, Any]] = []
        for art in entry["artifacts"]:
            filename = art["filename"]
            if filename not in siblings:
                raise ValueError(f"Artifact {filename} not found in {hf_repo}")
            sib = siblings[filename]
            download_url = f"https://huggingface.co/{hf_repo}/resolve/{hf_revision}/{filename}"

            lfs = sib.get("lfs")
            if lfs:
                size_bytes = int(lfs["size"])
                sha256 = lfs["sha256"]
            else:
                raw_data = raw_fetcher(download_url)
                size_bytes = len(raw_data)
                sha256 = hashlib.sha256(raw_data).hexdigest()

            artifacts_out.append(
                {
                    "filename": filename,
                    "role": art["role"],
                    "download_url": download_url,
                    "size_bytes": size_bytes,
                    "sha256": sha256,
                }
            )

        models_out.append(
            {
                "id": entry["id"],
                "name": entry["name"],
                "version": entry["version"],
                "family": entry["family"],
                "format": entry["format"],
                "target_apps": entry["target_apps"],
                "hf_repo": hf_repo,
                "hf_revision": hf_revision,
                "quant": entry["quant"],
                "min_ram_mb": entry["min_ram_mb"],
                "context_length": entry.get("context_length"),
                "prompt_template": entry.get("prompt_template"),
                "license": entry["license"],
                "status": entry["status"],
                "artifacts": artifacts_out,
            }
        )

    return {
        "schema_version": sources["schema_version"],
        "generated_at": datetime.now(UTC).replace(microsecond=0).isoformat(),
        "models": models_out,
    }


def write_feeds(manifest: dict[str, Any], feeds_dir: Path = FEEDS_DIR) -> list[Path]:
    feeds_dir.mkdir(parents=True, exist_ok=True)
    by_app: dict[str, list[dict[str, Any]]] = {}
    for model in manifest["models"]:
        for app in model["target_apps"]:
            by_app.setdefault(app, []).append(model)

    written: list[Path] = []
    for app, app_models in sorted(by_app.items()):
        feed_path = feeds_dir / f"{app}.json"
        feed_payload = {
            "schema_version": manifest["schema_version"],
            "generated_at": manifest["generated_at"],
            "app": app,
            "models": app_models,
        }
        feed_path.write_text(json.dumps(feed_payload, indent=2) + "\n", encoding="utf-8")
        written.append(feed_path)
    return written


def main() -> None:
    sources = yaml.safe_load(SOURCES_PATH.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    manifest = build_manifest(sources)
    jsonschema.validate(instance=manifest, schema=schema)

    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    feeds = write_feeds(manifest)
    print(f"Wrote {MANIFEST_PATH} ({len(manifest['models'])} models) and {len(feeds)} feeds.")


if __name__ == "__main__":
    main()

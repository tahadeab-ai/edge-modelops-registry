"""Minimal Python helper to resolve and verify a model artifact by ID."""

from __future__ import annotations

import hashlib
import json
import urllib.request
from pathlib import Path
from typing import Any

DEFAULT_MANIFEST_URL = (
    "https://raw.githubusercontent.com/tahadeab-ai/edge-modelops-registry/main/registry/manifest.json"
)


def fetch_manifest(url: str = DEFAULT_MANIFEST_URL) -> dict[str, Any]:
    with urllib.request.urlopen(url, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_model_by_id(model_id: str, manifest: dict[str, Any] | None = None) -> dict[str, Any]:
    data = manifest or fetch_manifest()
    for model in data["models"]:
        if model["id"] == model_id:
            return model
    raise KeyError(f"Model '{model_id}' not found in registry")


def verify_file_sha256(path: Path, expected_sha256: str) -> bool:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().lower() == expected_sha256.lower()

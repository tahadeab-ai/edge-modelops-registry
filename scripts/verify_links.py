"""Verify every download_url in registry/manifest.json resolves and matches size_bytes."""

from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "registry" / "manifest.json"


def verify_manifest_links(manifest_path: Path = MANIFEST_PATH) -> int:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    checked = 0
    for model in manifest["models"]:
        for art in model["artifacts"]:
            url = art["download_url"]
            expected_size = art["size_bytes"]
            req = urllib.request.Request(
                url,
                method="HEAD",
                headers={"User-Agent": "edge-modelops-registry/1.0"},
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                status = resp.status
                content_length = resp.headers.get("Content-Length")
            if status not in (200, 302):
                raise RuntimeError(f"Unexpected status {status} for {url}")
            if content_length is not None and int(content_length) != expected_size:
                raise RuntimeError(
                    f"Size mismatch for {url}: expected {expected_size}, got {content_length}"
                )
            checked += 1
            print(f"OK [{status}] {model['id']} / {art['filename']} ({expected_size} bytes)")
    return checked


if __name__ == "__main__":
    try:
        total = verify_manifest_links()
        print(f"Verified {total} artifact URLs.")
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"Verification failed: {exc}", file=sys.stderr)
        sys.exit(1)

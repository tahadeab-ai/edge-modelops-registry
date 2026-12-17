import json
from pathlib import Path

import jsonschema

from scripts.sync_manifest import build_manifest, write_feeds

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas" / "manifest.schema.json"


def test_build_manifest_and_feeds_with_mocked_hf(tmp_path: Path) -> None:
    sources = {
        "schema_version": "1.0.0",
        "models": [
            {
                "id": "demo-model",
                "name": "Demo Model",
                "version": "1.0.0",
                "family": "llm",
                "format": "gguf",
                "target_apps": ["silent-exec", "aravision-ai"],
                "hf_repo": "tahadhiab/demo-repo",
                "quant": "Q4_K_M",
                "min_ram_mb": 1024,
                "context_length": 4096,
                "prompt_template": "chatml",
                "license": "Apache-2.0",
                "status": "verified",
                "artifacts": [
                    {"filename": "demo.gguf", "role": "weights"},
                ],
            }
        ],
    }

    def mock_repo_fetcher(_url: str) -> dict:
        return {
            "sha": "a" * 40,
            "siblings": [
                {
                    "rfilename": "demo.gguf",
                    "lfs": {"size": 123456, "sha256": "b" * 64},
                }
            ],
        }

    manifest = build_manifest(sources, repo_fetcher=mock_repo_fetcher)
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.validate(instance=manifest, schema=schema)

    feeds = write_feeds(manifest, feeds_dir=tmp_path)
    assert len(feeds) == 2
    assert (tmp_path / "silent-exec.json").exists()
    assert (tmp_path / "aravision-ai.json").exists()

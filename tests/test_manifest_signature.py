"""Unit tests for Ed25519 manifest signing and fail-closed verification."""

from __future__ import annotations

from pathlib import Path

import pytest
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import (
    Encoding,
    NoEncryption,
    PrivateFormat,
    PublicFormat,
)

from scripts.verify_manifest_signature import main, sign_manifest, verify_manifest


def _generate_keypair_pem() -> tuple[bytes, bytes]:
    private_key = Ed25519PrivateKey.generate()
    private_pem = private_key.private_bytes(
        encoding=Encoding.PEM,
        format=PrivateFormat.PKCS8,
        encryption_algorithm=NoEncryption(),
    )
    public_pem = private_key.public_key().public_bytes(
        encoding=Encoding.PEM,
        format=PublicFormat.SubjectPublicKeyInfo,
    )
    return private_pem, public_pem


def test_valid_manifest_signature_passes(tmp_path: Path) -> None:
    priv_pem, pub_pem = _generate_keypair_pem()
    manifest = tmp_path / "manifest.json"
    manifest.write_text('{"models": []}\n', encoding="utf-8")

    sig_path = sign_manifest(manifest, priv_pem)
    assert sig_path.exists()
    assert verify_manifest(manifest, pub_pem, sig_path) is True


def test_tampered_manifest_fails_closed(tmp_path: Path) -> None:
    priv_pem, pub_pem = _generate_keypair_pem()
    manifest = tmp_path / "manifest.json"
    manifest.write_text('{"models": [{"id": "safe"}]}\n', encoding="utf-8")

    sig_path = sign_manifest(manifest, priv_pem)
    manifest.write_text('{"models": [{"id": "tampered"}]}\n', encoding="utf-8")

    with pytest.raises(InvalidSignature):
        verify_manifest(manifest, pub_pem, sig_path)


def test_invalid_signature_fails_closed(tmp_path: Path) -> None:
    priv_pem, pub_pem = _generate_keypair_pem()
    manifest = tmp_path / "manifest.json"
    manifest.write_text('{"models": []}\n', encoding="utf-8")

    sig_path = sign_manifest(manifest, priv_pem)
    sig_path.write_text("not-valid-base64!!!\n", encoding="utf-8")

    with pytest.raises(ValueError):
        verify_manifest(manifest, pub_pem, sig_path)


def test_missing_signature_fails_closed(tmp_path: Path) -> None:
    _, pub_pem = _generate_keypair_pem()
    manifest = tmp_path / "manifest.json"
    manifest.write_text('{"models": []}\n', encoding="utf-8")

    with pytest.raises(FileNotFoundError):
        verify_manifest(manifest, pub_pem)


def test_cli_require_signature_fails_closed_when_missing(tmp_path: Path) -> None:
    _, pub_pem = _generate_keypair_pem()
    manifest = tmp_path / "manifest.json"
    manifest.write_text('{"models": []}\n', encoding="utf-8")
    pub_file = tmp_path / "pub.pem"
    pub_file.write_bytes(pub_pem)

    rc = main(
        [
            "verify",
            "--manifest",
            str(manifest),
            "--pub-file",
            str(pub_file),
            "--require-signature",
        ]
    )
    assert rc == 1

"""Sign and verify registry manifests using Ed25519 signatures."""

from __future__ import annotations

import argparse
import base64
import binascii
import os
import sys
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)
from cryptography.hazmat.primitives.serialization import (
    load_pem_private_key,
    load_pem_public_key,
)

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST_PATH = ROOT / "registry" / "manifest.json"


def default_sig_path(manifest_path: Path) -> Path:
    return Path(f"{manifest_path}.sig")


def sign_manifest(
    manifest_path: Path,
    private_key_pem: bytes,
    sig_path: Path | None = None,
) -> Path:
    """Sign manifest_path bytes with an Ed25519 PEM private key."""
    key = load_pem_private_key(private_key_pem, password=None)
    if not isinstance(key, Ed25519PrivateKey):
        raise TypeError("Signing key must be an Ed25519 private key.")

    payload = manifest_path.read_bytes()
    signature = key.sign(payload)
    target = sig_path or default_sig_path(manifest_path)
    target.write_text(base64.b64encode(signature).decode("ascii") + "\n", encoding="utf-8")
    return target


def verify_manifest(
    manifest_path: Path,
    public_key_pem: bytes,
    sig_path: Path | None = None,
) -> bool:
    """Verify manifest_path bytes against an Ed25519 PEM public key and .sig file.

    Raises FileNotFoundError, ValueError, TypeError, or InvalidSignature on failure.
    """
    key = load_pem_public_key(public_key_pem)
    if not isinstance(key, Ed25519PublicKey):
        raise TypeError("Verification key must be an Ed25519 public key.")

    target = sig_path or default_sig_path(manifest_path)
    if not target.exists():
        raise FileNotFoundError(f"Signature file not found: {target}")

    raw_sig = target.read_text(encoding="utf-8").strip()
    try:
        signature = base64.b64decode(raw_sig, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError(f"Invalid base64 signature in {target}") from exc

    payload = manifest_path.read_bytes()
    key.verify(signature, payload)
    return True


def _load_key_bytes(file_path: str | None, env_name: str | None) -> bytes | None:
    if file_path:
        return Path(file_path).read_bytes()
    if env_name:
        val = os.environ.get(env_name, "").strip()
        if val:
            return val.encode("utf-8")
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sign or verify registry manifest with Ed25519.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    sign_p = subparsers.add_parser("sign", help="Sign a manifest file.")
    sign_p.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST_PATH)
    sign_p.add_argument("--sig", type=Path, default=None)
    sign_p.add_argument("--key-file", type=str, default=None)
    sign_p.add_argument("--key-env", type=str, default="MANIFEST_SIGNING_KEY")

    ver_p = subparsers.add_parser("verify", help="Verify a manifest signature.")
    ver_p.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST_PATH)
    ver_p.add_argument("--sig", type=Path, default=None)
    ver_p.add_argument("--pub-file", type=str, default=None)
    ver_p.add_argument("--pub-env", type=str, default="MANIFEST_SIGNING_PUBLIC_KEY")
    ver_p.add_argument(
        "--require-signature",
        action="store_true",
        help="Fail closed if signature or public key is missing.",
    )

    args = parser.parse_args(argv)

    if args.command == "sign":
        key_bytes = _load_key_bytes(args.key_file, args.key_env)
        if not key_bytes:
            print("Error: signing key not provided.", file=sys.stderr)
            return 1
        out = sign_manifest(args.manifest, key_bytes, args.sig)
        print(f"Signed {args.manifest} -> {out}")
        return 0

    if args.command == "verify":
        pub_bytes = _load_key_bytes(args.pub_file, args.pub_env)
        sig_target = args.sig or default_sig_path(args.manifest)

        if not pub_bytes or not sig_target.exists():
            if args.require_signature:
                print(
                    "Error: signature verification failed (missing public key or signature).",
                    file=sys.stderr,
                )
                return 1
            print("Skipping signature verification (no public key or signature file present).")
            return 0

        try:
            verify_manifest(args.manifest, pub_bytes, sig_target)
        except (InvalidSignature, ValueError, TypeError, FileNotFoundError) as exc:
            print(f"Signature verification failed: {exc}", file=sys.stderr)
            return 1

        print(f"Verified Ed25519 signature for {args.manifest}")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())

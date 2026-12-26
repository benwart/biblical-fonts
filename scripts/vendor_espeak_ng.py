#!/usr/bin/env python3
"""Fetch and verify pinned espeak-ng WASM assets for Lectio live TTS.

Downloads ``espeak-ng@1.0.2`` from the npm registry, verifies the exact
tarball and extracted file SHA-256 digests, and writes ``espeak-ng.js``,
``espeak-ng.wasm``, and the verbatim GPL-3.0 ``LICENSE`` into
``docs/assets/vendor/espeak-ng/``.
"""

from __future__ import annotations

import hashlib
import io
import sys
import tarfile
import urllib.request
from pathlib import Path

PACKAGE_VERSION = "1.0.2"
TARBALL_URL = f"https://registry.npmjs.org/espeak-ng/-/espeak-ng-{PACKAGE_VERSION}.tgz"
TARBALL_SHA256 = "01ba93df87f0e8deefd01803a64f299a42b8ded400a5b6673b1ae226b90abc05"

# Map of destination filename -> (tarball member path, expected SHA-256)
EXPECTED_FILES: dict[str, tuple[str, str]] = {
    "espeak-ng.js": (
        "package/dist/espeak-ng.js",
        "406c6655a6cacf34d84fc69dc4478c81b71518809080ce2d05df1b706d76429d",
    ),
    "espeak-ng.wasm": (
        "package/dist/espeak-ng.wasm",
        "10d24bb7e4124e983aa9cd8cd96c52c8ea4b607d81956ec70846684e2827d532",
    ),
    "LICENSE": (
        "package/LICENSE",
        "3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986",
    ),
}

REPO_ROOT = Path(__file__).resolve().parent.parent
VENDOR_DIR = REPO_ROOT / "docs" / "assets" / "vendor" / "espeak-ng"


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def is_vendored(vendor_dir: Path = VENDOR_DIR) -> bool:
    """Return True if all expected files exist and match their SHA-256 digests."""
    for dest_name, (_member, expected_hash) in EXPECTED_FILES.items():
        dest_path = vendor_dir / dest_name
        if not dest_path.is_file():
            return False
        if _sha256_file(dest_path) != expected_hash:
            return False
    return True


def fetch_and_extract(vendor_dir: Path = VENDOR_DIR) -> None:
    """Download, verify, and extract pinned espeak-ng assets."""
    if is_vendored(vendor_dir):
        print(f"espeak-ng@{PACKAGE_VERSION} already vendored and verified in {vendor_dir}")
        return

    print(f"Downloading {TARBALL_URL} ...")
    req = urllib.request.Request(
        TARBALL_URL,
        headers={"User-Agent": "biblical-fonts-vendor-espeak-ng/1.0"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        tarball_bytes = resp.read()

    actual_tarball_hash = _sha256_bytes(tarball_bytes)
    if actual_tarball_hash != TARBALL_SHA256:
        raise RuntimeError(
            f"Tarball SHA-256 mismatch: expected {TARBALL_SHA256}, got {actual_tarball_hash}"
        )

    vendor_dir.mkdir(parents=True, exist_ok=True)

    with tarfile.open(fileobj=io.BytesIO(tarball_bytes), mode="r:gz") as tf:
        for dest_name, (member_path, expected_hash) in EXPECTED_FILES.items():
            member = tf.extractfile(member_path)
            if member is None:
                raise RuntimeError(f"Missing expected archive member: {member_path}")
            content = member.read()
            actual_hash = _sha256_bytes(content)
            if actual_hash != expected_hash:
                raise RuntimeError(
                    f"File SHA-256 mismatch for {dest_name}: "
                    f"expected {expected_hash}, got {actual_hash}"
                )
            (vendor_dir / dest_name).write_bytes(content)

    print(f"Vendored espeak-ng@{PACKAGE_VERSION} into {vendor_dir}")


def main() -> int:
    try:
        fetch_and_extract()
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

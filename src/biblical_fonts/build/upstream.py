"""Pinned upstream base font acquisition with SHA-256 verification."""

from __future__ import annotations

import hashlib
import urllib.request
from pathlib import Path

SOURCE_SERIF_4_URL = (
    "https://raw.githubusercontent.com/adobe-fonts/source-serif/"
    "4.005R/TTF/SourceSerif4-Regular.ttf"
)
SOURCE_SERIF_4_SHA256 = (
    "e5a4ee6a3d87bb9024796be390c6771e2a0eb1883dae25effaf57ca01668e24b"
)
DEFAULT_CACHE_RELPATH = Path(".cache/upstream/SourceSerif4-Regular.ttf")


def compute_sha256(path: Path) -> str:
    """Return lowercase hexadecimal SHA-256 digest for a file."""
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_sha256(path: Path, expected_sha256: str) -> None:
    """Raise ValueError if file SHA-256 does not match expected_sha256."""
    actual = compute_sha256(path)
    if actual != expected_sha256:
        raise ValueError(
            f"SHA-256 mismatch for {path}: expected {expected_sha256}, got {actual}"
        )


def ensure_upstream_font(
    repo_root: Path,
    *,
    url: str = SOURCE_SERIF_4_URL,
    expected_sha256: str = SOURCE_SERIF_4_SHA256,
    cache_relpath: Path = DEFAULT_CACHE_RELPATH,
) -> Path:
    """Return verified path to the cached upstream TTF, downloading if absent."""
    cache_path = repo_root / cache_relpath
    if cache_path.exists():
        verify_sha256(cache_path, expected_sha256)
        return cache_path

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = cache_path.with_suffix(".ttf.tmp")
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            data = response.read()
        tmp_path.write_bytes(data)
        verify_sha256(tmp_path, expected_sha256)
        tmp_path.replace(cache_path)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink()
        raise
    return cache_path

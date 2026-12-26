#!/usr/bin/env python3
"""Fetch and verify pinned ONNX Runtime Web + CC0 Piper VITS assets for Lectio TTS.

Downloads ``onnxruntime-web@1.21.0`` from the npm registry (extracting only the
three pinned SIMD WASM files via ``TarFile.extractfile``) and three CC0 Piper
VITS voice models from ``rhasspy/piper-voices`` into
``docs/assets/vendor/neural-tts/``. Every archive and file is verified against
its pinned SHA-256 digest, and already-verified files are skipped.
"""

from __future__ import annotations

import hashlib
import io
import sys
import tarfile
import urllib.request
from pathlib import Path

ORT_VERSION = "1.21.0"
ORT_TARBALL_URL = (
    f"https://registry.npmjs.org/onnxruntime-web/-/onnxruntime-web-{ORT_VERSION}.tgz"
)
ORT_TARBALL_SHA256 = "9c6b3e0955aa8bc61b69f62873bb3bdb021010a6d1550b6a638a74af353f445c"

# Destination filename under ort/ -> (tarball member path, expected SHA-256)
ORT_FILES: dict[str, tuple[str, str]] = {
    "ort.wasm.min.mjs": (
        "package/dist/ort.wasm.min.mjs",
        "5118f6b62b123b74a7af80dccd6dc96d3651a39d02b37edfc0d9831982f1f898",
    ),
    "ort-wasm-simd-threaded.mjs": (
        "package/dist/ort-wasm-simd-threaded.mjs",
        "e9ba2350c370278fc90108f1514fb9ce6a4051341ab977b5b0dca7eca9e78dfa",
    ),
    "ort-wasm-simd-threaded.wasm": (
        "package/dist/ort-wasm-simd-threaded.wasm",
        "06b3f98e5aa2fffec1e3ac57a48bf1073828c6624e14d210750bc596c2e35d65",
    ),
}

PIPER_BASE_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/main/"

# lang -> {dest filename -> (upstream relative path, expected SHA-256)}
VOICE_FILES: dict[str, dict[str, tuple[str, str]]] = {
    "latin": {
        "model.onnx": (
            "it/it_IT/paola/medium/it_IT-paola-medium.onnx",
            "f9b8658aa8c01f8280aa88488f6e7643a639b6225a81514c40440a01f6364a20",
        ),
        "model.onnx.json": (
            "it/it_IT/paola/medium/it_IT-paola-medium.onnx.json",
            "10e46e8534dd2d4051f1534ba6542f189f854454acea44a6d45ff464a83260fa",
        ),
        "MODEL_CARD": (
            "it/it_IT/paola/medium/MODEL_CARD",
            "5213acedfdf04bacd511b8635697741a753aac40b769e64d9c52a58b56f78950",
        ),
    },
    "greek": {
        "model.onnx": (
            "el/el_GR/rapunzelina/medium/el_GR-rapunzelina-medium.onnx",
            "02d4d1ad78f26f6931672536b77034efdc55dbc827ce3cdbedec14fbf8d0288d",
        ),
        "model.onnx.json": (
            "el/el_GR/rapunzelina/medium/el_GR-rapunzelina-medium.onnx.json",
            "b612d17c62dd01b48ccfa9b0b11ab147ec50eb3802dd4f76e6a6838900b018c1",
        ),
        "MODEL_CARD": (
            "el/el_GR/rapunzelina/medium/MODEL_CARD",
            "bcb6d4bec566a5108a02dcdca292f4ab9a0e856ecc25ed6f8bbccdacb5ab96ef",
        ),
    },
    "hebrew": {
        "model.onnx": (
            "de/de_DE/thorsten/medium/de_DE-thorsten-medium.onnx",
            "fd270eb3d1ebf91d763f8a0f949b1b1bebdfefaea18c3aaf8577dd34536e064f",
        ),
        "model.onnx.json": (
            "de/de_DE/thorsten/medium/de_DE-thorsten-medium.onnx.json",
            "e5bb7410dcbbcc0be6f4544f6bc66612b315ab5cb3099ec44bb46d860bc7cca9",
        ),
        "MODEL_CARD": (
            "de/de_DE/thorsten/medium/MODEL_CARD",
            "c638118fb06eb07d59e60270097c250cf2de81a037320a8a6306fec652ad13b0",
        ),
    },
}

USER_AGENT = "biblical-fonts-vendor-neural-tts/1.0"
CHUNK_SIZE = 1024 * 256
REPO_ROOT = Path(__file__).resolve().parent.parent
VENDOR_DIR = REPO_ROOT / "docs" / "assets" / "vendor" / "neural-tts"


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(CHUNK_SIZE), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _file_matches(path: Path, expected_hash: str) -> bool:
    return path.is_file() and _sha256_file(path) == expected_hash


def is_ort_vendored(vendor_dir: Path = VENDOR_DIR) -> bool:
    """Return True if all pinned ORT runtime files exist and match SHA-256."""
    ort_dir = vendor_dir / "ort"
    return all(
        _file_matches(ort_dir / dest_name, expected_hash)
        for dest_name, (_member, expected_hash) in ORT_FILES.items()
    )


def is_vendored(vendor_dir: Path = VENDOR_DIR) -> bool:
    """Return True if ORT runtime and all 3 voice models exist and match SHA-256."""
    if not is_ort_vendored(vendor_dir):
        return False
    for lang, files in VOICE_FILES.items():
        voice_dir = vendor_dir / "voices" / lang
        for dest_name, (_rel_url, expected_hash) in files.items():
            if not _file_matches(voice_dir / dest_name, expected_hash):
                return False
    return True


def _fetch_ort(vendor_dir: Path) -> None:
    ort_dir = vendor_dir / "ort"
    if is_ort_vendored(vendor_dir):
        print(f"onnxruntime-web@{ORT_VERSION} already vendored and verified in {ort_dir}")
        return

    print(f"Downloading {ORT_TARBALL_URL} ...")
    req = urllib.request.Request(ORT_TARBALL_URL, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=120) as resp:
        tarball_bytes = resp.read()

    actual_tarball_hash = _sha256_bytes(tarball_bytes)
    if actual_tarball_hash != ORT_TARBALL_SHA256:
        raise RuntimeError(
            f"ORT tarball SHA-256 mismatch: expected {ORT_TARBALL_SHA256}, "
            f"got {actual_tarball_hash}"
        )

    ort_dir.mkdir(parents=True, exist_ok=True)

    with tarfile.open(fileobj=io.BytesIO(tarball_bytes), mode="r:gz") as tf:
        for dest_name, (member_path, expected_hash) in ORT_FILES.items():
            member = tf.extractfile(member_path)
            if member is None:
                raise RuntimeError(f"Missing expected archive member: {member_path}")
            content = member.read()
            actual_hash = _sha256_bytes(content)
            if actual_hash != expected_hash:
                raise RuntimeError(
                    f"ORT file SHA-256 mismatch for {dest_name}: "
                    f"expected {expected_hash}, got {actual_hash}"
                )
            (ort_dir / dest_name).write_bytes(content)

    print(f"Vendored onnxruntime-web@{ORT_VERSION} into {ort_dir}")


def _download_verified_file(url: str, dest_path: Path, expected_hash: str) -> None:
    if _file_matches(dest_path, expected_hash):
        print(f"Already verified: {dest_path}")
        return

    dest_path.parent.mkdir(parents=True, exist_ok=True)
    part_path = dest_path.with_name(dest_path.name + ".part")

    print(f"Downloading {url} -> {dest_path} ...")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    digest = hashlib.sha256()
    try:
        with urllib.request.urlopen(req, timeout=300) as resp, part_path.open("wb") as out:
            while True:
                chunk = resp.read(CHUNK_SIZE)
                if not chunk:
                    break
                digest.update(chunk)
                out.write(chunk)

        actual_hash = digest.hexdigest()
        if actual_hash != expected_hash:
            raise RuntimeError(
                f"SHA-256 mismatch for {dest_path.name}: "
                f"expected {expected_hash}, got {actual_hash}"
            )
        part_path.replace(dest_path)
    except Exception:
        part_path.unlink(missing_ok=True)
        raise


def fetch_and_verify(vendor_dir: Path = VENDOR_DIR) -> None:
    """Download and SHA-256 verify ORT runtime and all 3 CC0 Piper voices."""
    _fetch_ort(vendor_dir)
    for lang, files in VOICE_FILES.items():
        voice_dir = vendor_dir / "voices" / lang
        for dest_name, (rel_url, expected_hash) in files.items():
            _download_verified_file(
                PIPER_BASE_URL + rel_url,
                voice_dir / dest_name,
                expected_hash,
            )
    print(f"All neural TTS assets vendored and verified in {vendor_dir}")


def main() -> int:
    try:
        fetch_and_verify()
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

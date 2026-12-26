from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
AUDIO_DIR = REPO_ROOT / "docs" / "assets" / "audio"
AUDIO_JS = REPO_ROOT / "docs" / "javascripts" / "audio.js"
DOCS_DIR = REPO_ROOT / "docs"

EXPECTED_CLIP_COUNT = 56
MAX_TOTAL_AUDIO_BYTES = 1_200_000


def _parse_allowed_audio_ids() -> set[str]:
    source = AUDIO_JS.read_text(encoding="utf-8")
    match = re.search(r"ALLOWED_AUDIO_IDS\s*=\s*new\s+Set\(\[(.*?)\]\)", source, re.DOTALL)
    assert match is not None, "ALLOWED_AUDIO_IDS Set not found in docs/javascripts/audio.js"
    return set(re.findall(r'"([a-z0-9_]+)"', match.group(1)))


def test_allowed_audio_ids_count() -> None:
    allowed = _parse_allowed_audio_ids()
    assert len(allowed) == EXPECTED_CLIP_COUNT


def test_all_audio_clips_exist_and_are_valid_m4a() -> None:
    allowed = _parse_allowed_audio_ids()
    actual_files = {p.stem for p in AUDIO_DIR.glob("*.m4a")}

    assert actual_files == allowed, (
        f"Mismatch between docs/assets/audio/*.m4a and ALLOWED_AUDIO_IDS: "
        f"missing={sorted(allowed - actual_files)}, extra={sorted(actual_files - allowed)}"
    )

    total_bytes = 0
    for clip_id in sorted(allowed):
        path = AUDIO_DIR / f"{clip_id}.m4a"
        data = path.read_bytes()
        assert len(data) > 0, f"{path} is empty"
        assert data[4:8] == b"ftyp", f"{path} missing MP4 ftyp box header (got {data[:12]!r})"
        total_bytes += len(data)

    assert total_bytes < MAX_TOTAL_AUDIO_BYTES, (
        f"Total audio size {total_bytes:,} bytes exceeds budget {MAX_TOTAL_AUDIO_BYTES:,} bytes"
    )


def test_all_markdown_audio_references_are_allowlisted_and_present() -> None:
    allowed = _parse_allowed_audio_ids()
    pattern = re.compile(r'data-audio-id="([^"]+)"')
    referenced: list[tuple[Path, str]] = []

    for md_path in sorted(DOCS_DIR.rglob("*.md")):
        text = md_path.read_text(encoding="utf-8")
        for clip_id in pattern.findall(text):
            referenced.append((md_path, clip_id))

    for md_path, clip_id in referenced:
        assert clip_id in allowed, f"{md_path} references non-allowlisted data-audio-id={clip_id!r}"
        assert (AUDIO_DIR / f"{clip_id}.m4a").is_file(), (
            f"{md_path} references missing audio file {clip_id}.m4a"
        )


def test_audio_js_security_hygiene() -> None:
    source = AUDIO_JS.read_text(encoding="utf-8")
    assert "innerHTML" not in source
    assert "eval(" not in source
    assert "http://" not in source
    assert "https://" not in source

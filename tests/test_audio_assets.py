from __future__ import annotations

import importlib.util
import math
import re
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
AUDIO_DIR = REPO_ROOT / "docs" / "assets" / "audio"
AUDIO_JS = REPO_ROOT / "docs" / "javascripts" / "audio.js"
DOCS_DIR = REPO_ROOT / "docs"
GENERATE_AUDIO_PY = REPO_ROOT / "scripts" / "generate_audio.py"
IPA_RECORDINGS_PY = REPO_ROOT / "scripts" / "ipa_recordings.py"
AFCONVERT_BIN = Path("/usr/bin/afconvert")

EXPECTED_CLIP_COUNT = 56
MAX_TOTAL_AUDIO_BYTES = 1_400_000
MIN_DURATION_SEC = 1.0
MAX_DURATION_SEC = 6.0
MIN_DECODED_RMS = 0.02
MIN_TAIL_SILENCE_MS = 50


def _load_generate_audio_module():
    spec = importlib.util.spec_from_file_location("generate_audio", GENERATE_AUDIO_PY)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _load_ipa_recordings_module():
    spec = importlib.util.spec_from_file_location("ipa_recordings", IPA_RECORDINGS_PY)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _parse_allowed_audio_ids() -> set[str]:
    source = AUDIO_JS.read_text(encoding="utf-8")
    match = re.search(r"ALLOWED_AUDIO_IDS\s*=\s*new\s+Set\(\[(.*?)\]\)", source, re.DOTALL)
    assert match is not None, "ALLOWED_AUDIO_IDS Set not found in docs/javascripts/audio.js"
    return set(re.findall(r'"([a-z0-9_]+)"', match.group(1)))


def _parse_m4a_duration_sec(data: bytes) -> float:
    """Parse duration in seconds from the MP4 moov/mvhd box."""
    offset = 0
    end = len(data)

    def _find_mvhd(start: int, stop: int) -> float | None:
        pos = start
        while pos + 8 <= stop:
            size, box_type = struct.unpack(">I4s", data[pos : pos + 8])
            if size == 1 and pos + 16 <= stop:
                size = struct.unpack(">Q", data[pos + 8 : pos + 16])[0]
                header = 16
            else:
                header = 8
            if size < header or pos + size > stop:
                break
            if box_type == b"moov":
                res = _find_mvhd(pos + header, pos + size)
                if res is not None:
                    return res
            elif box_type == b"mvhd":
                version = data[pos + header]
                if version == 0:
                    timescale, duration = struct.unpack(
                        ">II", data[pos + header + 12 : pos + header + 20]
                    )
                else:
                    timescale, duration = struct.unpack(
                        ">IQ", data[pos + header + 20 : pos + header + 32]
                    )
                if timescale > 0:
                    return duration / timescale
            pos += size
        return None

    dur = _find_mvhd(offset, end)
    assert dur is not None, "Missing moov/mvhd duration box in MP4/M4A file"
    return dur


def _decode_m4a_stats(m4a_path: Path, tmp_dir: Path) -> tuple[float, float]:
    """Return (rms, trailing_silence_ms) for a decoded .m4a clip."""
    wav_path = tmp_dir / f"{m4a_path.stem}.wav"
    subprocess.run(
        [
            str(AFCONVERT_BIN),
            "-f",
            "WAVE",
            "-d",
            "LEI16",
            str(m4a_path),
            str(wav_path),
        ],
        check=True,
    )
    with wave.open(str(wav_path), "rb") as wf:
        sample_rate = wf.getframerate()
        frames = wf.readframes(wf.getnframes())
    n_samples = len(frames) // 2
    assert n_samples > 0, f"{m4a_path} decoded to 0 PCM samples"
    samples = struct.unpack(f"<{n_samples}h", frames)
    mean_sq = sum((s / 32768.0) ** 2 for s in samples) / n_samples
    last_loud = n_samples - 1
    threshold = int(0.01 * 32768)
    while last_loud > 0 and abs(samples[last_loud]) < threshold:
        last_loud -= 1
    tail_silence_ms = ((n_samples - 1 - last_loud) / sample_rate) * 1000.0
    return math.sqrt(mean_sq), tail_silence_ms


def test_allowed_audio_ids_count() -> None:
    allowed = _parse_allowed_audio_ids()
    assert len(allowed) == EXPECTED_CLIP_COUNT

    ga = _load_generate_audio_module()
    manifest_ids = {clip.clip_id for clip in ga.AUDIO_CLIPS}
    assert manifest_ids == allowed


def test_all_audio_clips_exist_and_are_valid_m4a() -> None:
    allowed = _parse_allowed_audio_ids()
    actual_files = {p.stem for p in AUDIO_DIR.glob("*.m4a")}

    assert actual_files == allowed, (
        f"Mismatch between docs/assets/audio/*.m4a and ALLOWED_AUDIO_IDS: "
        f"missing={sorted(allowed - actual_files)}, extra={sorted(actual_files - allowed)}"
    )

    total_bytes = 0
    with tempfile.TemporaryDirectory(prefix="lectio-audio-verify-") as tmp:
        tmp_dir = Path(tmp)
        for clip_id in sorted(allowed):
            path = AUDIO_DIR / f"{clip_id}.m4a"
            data = path.read_bytes()
            assert len(data) > 0, f"{path} is empty"
            assert data[4:8] == b"ftyp", (
                f"{path} missing MP4 ftyp box header (got {data[:12]!r})"
            )
            dur = _parse_m4a_duration_sec(data)
            assert MIN_DURATION_SEC <= dur <= MAX_DURATION_SEC, (
                f"{path} duration {dur:.2f}s outside [{MIN_DURATION_SEC}, {MAX_DURATION_SEC}]s"
            )
            if AFCONVERT_BIN.is_file():
                rms, tail_silence_ms = _decode_m4a_stats(path, tmp_dir)
                assert rms >= MIN_DECODED_RMS, (
                    f"{path} decoded RMS {rms:.4f} below {MIN_DECODED_RMS}"
                )
                assert tail_silence_ms >= MIN_TAIL_SILENCE_MS, (
                    f"{path} trailing silence {tail_silence_ms:.1f}ms below "
                    f"{MIN_TAIL_SILENCE_MS}ms (risk of clipped final syllable)"
                )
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

    assert len(referenced) > 0
    for md_path, clip_id in referenced:
        assert clip_id in allowed, (
            f"{md_path} references non-allowlisted data-audio-id={clip_id!r}"
        )
        assert (AUDIO_DIR / f"{clip_id}.m4a").is_file(), (
            f"{md_path} references missing audio file {clip_id}.m4a"
        )


def test_legend_example_text_matches_audio_manifest() -> None:
    ga = _load_generate_audio_module()
    clips_by_id = ga.CLIPS_BY_ID
    pattern = re.compile(r'data-audio-id="([^"]+)"')

    legend_docs = [
        DOCS_DIR / "phonetics.md",
        DOCS_DIR / "fonts" / "latin.md",
        DOCS_DIR / "fonts" / "greek.md",
        DOCS_DIR / "fonts" / "hebrew.md",
    ]
    checked_rows = 0
    for md_path in legend_docs:
        for lineno, line in enumerate(md_path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.startswith("|"):
                continue
            match = pattern.search(line)
            if not match:
                continue
            clip_id = match.group(1)
            clip = clips_by_id[clip_id]
            if clip.kind != "legend":
                continue
            # Strip HTML tags and markdown emphasis (*, `) so bolded partial words
            # like f**a**ther normalize cleanly to "father".
            plain_row = re.sub(r"<[^>]+>", "", line).replace("*", "").replace("`", "")
            assert clip.example_word.lower() in plain_row.lower(), (
                f"{md_path}:{lineno} ({clip_id}) does not contain expected example "
                f"{clip.example_word!r}: {plain_row}"
            )
            checked_rows += 1

    assert checked_rows >= 53


def test_generate_audio_uses_neural_piper_not_say_or_espeak() -> None:
    source = GENERATE_AUDIO_PY.read_text(encoding="utf-8")
    assert "/usr/bin/say" not in source
    assert "espeak" not in source.lower()
    assert "en_US-joe-medium" in source
    assert "synthesize_neural_clips.mjs" in source


def test_generate_audio_manifest_prevents_truncation_and_hallucination() -> None:
    ga = _load_generate_audio_module()
    for clip in ga.AUDIO_CLIPS:
        if clip.kind == "legend":
            assert clip.sound_voice != "greek", (
                f"{clip.clip_id}: isolated legend sounds must not use greek voice "
                "(el_GR-rapunzelina-medium hallucinates on 1-syllable inputs)"
            )
            assert clip.english_ipa.endswith("."), (
                f"{clip.clip_id}: english_ipa must end with '.' for natural release"
            )
        elif clip.kind == "phrase":
            assert clip.phrase_text.endswith((".", "׃", "?", "!")), (
                f"{clip.clip_id}: phrase_text must end with sentence punctuation"
            )


def test_audio_js_security_hygiene() -> None:
    source = AUDIO_JS.read_text(encoding="utf-8")
    assert "innerHTML" not in source
    assert "eval(" not in source
    assert "http://" not in source
    assert "https://" not in source


def test_human_ipa_manifest_licenses_hashes_and_attribution() -> None:
    ga = _load_generate_audio_module()
    ipa_mod = _load_ipa_recordings_module()
    phonetics_md = (DOCS_DIR / "phonetics.md").read_text(encoding="utf-8")
    attribution_md = (AUDIO_DIR / "ATTRIBUTION.md").read_text(encoding="utf-8")

    assert "## Audio Attribution & Licenses" in phonetics_md
    assert "en_US-joe-medium" in phonetics_md
    assert "it_IT-paola-medium" in phonetics_md
    assert "el_GR-rapunzelina-medium" in phonetics_md
    assert "de_DE-thorsten-medium" in phonetics_md
    assert len(attribution_md) > 100

    for page_name in ("latin.md", "greek.md", "hebrew.md"):
        page_text = (DOCS_DIR / "fonts" / page_name).read_text(encoding="utf-8")
        assert "../phonetics.md#audio-attribution-licenses" in page_text, (
            f"docs/fonts/{page_name} missing attribution link to phonetics.md"
        )

    sha256_re = re.compile(r"^[0-9a-f]{64}$")
    used_keys: set[str] = set()
    human_clip_count = 0
    for clip in ga.AUDIO_CLIPS:
        if clip.clip_id.startswith(("v_", "c_", "d_")):
            human_clip_count += 1
            assert clip.sound_voice == "human_ipa", (
                f"{clip.clip_id} must use human_ipa sound_voice"
            )
            assert len(clip.ipa_sources) >= 1, f"{clip.clip_id} missing ipa_sources"
            for key in clip.ipa_sources:
                assert key in ipa_mod.IPA_RECORDINGS, (
                    f"{clip.clip_id} references unknown IPA key {key!r}"
                )
                used_keys.add(key)
        else:
            assert clip.ipa_sources == (), (
                f"{clip.clip_id} (modifier/phrase) should remain on neural Piper voice"
            )

    assert human_clip_count == 50
    assert used_keys == set(ipa_mod.IPA_RECORDINGS.keys())

    for key, rec in ipa_mod.IPA_RECORDINGS.items():
        assert sha256_re.match(rec.sha256), f"{key}: invalid SHA-256 {rec.sha256!r}"
        assert "NC" not in rec.license.upper(), f"{key}: forbidden NC license {rec.license!r}"
        assert "ND" not in rec.license.upper(), f"{key}: forbidden ND license {rec.license!r}"
        assert rec.license in ipa_mod.ALLOWED_LICENSES, (
            f"{key}: unapproved license {rec.license!r}"
        )
        assert rec.page_url.startswith("https://commons.wikimedia.org/wiki/File:")
        assert rec.download_url.startswith("https://upload.wikimedia.org/wikipedia/commons/")
        assert rec.filename in phonetics_md, (
            f"{rec.filename} missing from Audio Attribution & Licenses in docs/phonetics.md"
        )
        assert rec.author in phonetics_md, (
            f"Author {rec.author!r} for {rec.filename} missing from docs/phonetics.md"
        )


def test_no_raw_audio_or_model_binaries_tracked_in_git() -> None:
    result = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "ls-files"],
        check=True,
        capture_output=True,
        text=True,
    )
    forbidden_exts = (".ogg", ".oga", ".wav", ".onnx")
    tracked_forbidden = [
        line
        for line in result.stdout.splitlines()
        if line.lower().endswith(forbidden_exts)
    ]
    assert tracked_forbidden == [], (
        f"Raw audio/model files must never be tracked in git: {tracked_forbidden}"
    )

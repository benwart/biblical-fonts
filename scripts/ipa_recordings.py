"""Pinned Wikimedia Commons human IPA recordings for Lectio phonetic legends.

Every recording is verified against its pinned SHA-256 digest before use and
cached locally under ``.cache/ipa-recordings/`` (gitignored). Only permissive
open licenses (Public Domain, CC0, CC BY, CC BY-SA) are allowed; Non-Commercial
(NC) and No-Derivatives (ND) licenses are rejected.
"""

from __future__ import annotations

import hashlib
import math
import shutil
import struct
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
IPA_CACHE_DIR = REPO_ROOT / ".cache" / "ipa-recordings"
AFCONVERT_BIN = "/usr/bin/afconvert"
USER_AGENT = "biblical-fonts/1.0 (https://github.com/benwart/biblical-fonts)"

SAMPLE_RATE = 22050
TARGET_RMS = 0.14
MAX_PEAK = 0.90
TRIM_THRESHOLD = 0.008
TRIM_MARGIN_MS = 45
FADE_MS = 10
VOWEL_CROSSFADE_MS = 75
CLUSTER_CROSSFADE_MS = 35
UTTERANCE_GAP_MS = 150
UTTERANCE_RMS_THRESHOLD = 0.015

ALLOWED_LICENSES: frozenset[str] = frozenset(
    {
        "Public domain",
        "CC0 1.0",
        "CC BY 3.0",
        "CC BY 4.0",
        "CC BY-SA 3.0",
        "CC BY-SA 4.0",
    }
)

CC_BY_SA_3_URL = "https://creativecommons.org/licenses/by-sa/3.0/"
CC0_1_URL = "https://creativecommons.org/publicdomain/zero/1.0/"
PUBLIC_DOMAIN_URL = "https://creativecommons.org/publicdomain/mark/1.0/"


@dataclass(frozen=True)
class IpaRecording:
    key: str
    ipa: str
    filename: str
    page_url: str
    download_url: str
    sha256: str
    author: str
    license: str
    license_url: str
    is_vowel: bool = False


def _rec(
    key: str,
    ipa: str,
    filename: str,
    upload_subpath: str,
    sha256: str,
    author: str,
    *,
    license_name: str = "CC BY-SA 3.0",
    license_url: str = CC_BY_SA_3_URL,
    is_vowel: bool = False,
) -> IpaRecording:
    return IpaRecording(
        key=key,
        ipa=ipa,
        filename=filename,
        page_url=f"https://commons.wikimedia.org/wiki/File:{filename}",
        download_url=f"https://upload.wikimedia.org/wikipedia/commons/{upload_subpath}/{filename}",
        sha256=sha256,
        author=author,
        license=license_name,
        license_url=license_url,
        is_vowel=is_vowel,
    )


IPA_RECORDINGS: dict[str, IpaRecording] = {
    rec.key: rec
    for rec in (
        # 8 Pure Vowels
        _rec(
            "a",
            "/a/",
            "Open_front_unrounded_vowel.ogg",
            "6/65",
            "bfb25c2357cbd18b1a906712b676fb3a878682218514e0c3c68975c81a40b06f",
            "Denelson83",
            is_vowel=True,
        ),
        _rec(
            "e",
            "/e/",
            "Close-mid_front_unrounded_vowel.ogg",
            "6/6c",
            "521ff5063c0893d8da87c2ad7b07a0e28995741a5856f821d4cbf8628820eff6",
            "Denelson83",
            is_vowel=True,
        ),
        _rec(
            "eh",
            "/ɛ/",
            "Open-mid_front_unrounded_vowel.ogg",
            "7/71",
            "dbc669c265420874b1473283d51daed1ad047fa41e45bd0486aa9b4627423643",
            "Terfili",
            is_vowel=True,
        ),
        _rec(
            "i",
            "/i/",
            "Close_front_unrounded_vowel.ogg",
            "9/91",
            "b56dd3aaa59b5a7b1dc61892d1386652d5937fb0eccca8fe8e7faaea6b90b69d",
            "Denelson83",
            is_vowel=True,
        ),
        _rec(
            "o_open",
            "/ɔ/",
            "Open-mid_back_rounded_vowel.ogg",
            "0/02",
            "0021391dffa482c797d5a56f8083b3552214a3b8938c64ea36f7fae2689d6228",
            "Denelson83",
            is_vowel=True,
        ),
        _rec(
            "o_close",
            "/o/",
            "Close-mid_back_rounded_vowel.ogg",
            "8/84",
            "cef0c5c4b905afac7d4405b6838ca310d4035a05e6731cb113e349b29ed23c26",
            "Denelson83",
            is_vowel=True,
        ),
        _rec(
            "y_rounded",
            "/y/",
            "Close_front_rounded_vowel.ogg",
            "e/ea",
            "bb9e0d282833df34798417b028c0d00683a67bcdb24e89a7e930221570224d4b",
            "Denelson83",
            is_vowel=True,
        ),
        _rec(
            "u",
            "/u/",
            "Close_back_rounded_vowel.ogg",
            "5/5d",
            "3597a60cbf5197882365d58a4251db925f9f6855ba8c612e870817cb9eab8bac",
            "Denelson83",
            is_vowel=True,
        ),
        # 16 Simple Consonants
        _rec(
            "b",
            "/b/",
            "Voiced_bilabial_plosive.ogg",
            "2/2c",
            "a91f7aee6c44ad70cbbf9d298d7b572cbf77afcb6923b3e3b9f4f6c91f9e7f53",
            "Peter Isotalo",
        ),
        _rec(
            "d",
            "/d/",
            "Voiced_alveolar_plosive.ogg",
            "0/01",
            "9d833251f2ae491d1173bfa432eb591e998879e84cd2043d4eb6158fcec99269",
            "Peter Isotalo",
        ),
        _rec(
            "f",
            "/f/",
            "Voiceless_labiodental_fricative.ogg",
            "3/33",
            "72176c9094f87ee551ad6c2b280a378a5526b2829b4baf6654c1a093511886a0",
            "Peter Isotalo",
        ),
        _rec(
            "g",
            "/ɡ/",
            "Voiced_velar_plosive.ogg",
            "b/b4",
            "f7c4d9063f8243c1d8691cc75abdb09a7adb9a3d9317f6371bd2302701c8e1de",
            "Peter Isotalo",
        ),
        _rec(
            "h",
            "/h/",
            "Voiceless_glottal_fricative.ogg",
            "d/da",
            "c481ccf55706f43cac3666ae5546c636f7c826482f802e8327408eddf8034ed8",
            "Peter Isotalo",
        ),
        _rec(
            "k",
            "/k/",
            "Voiceless_velar_plosive.ogg",
            "e/e3",
            "5285ace1a53693315f32ad2c5faa9f87efe8690396685562877309a93dd9ecec",
            "Peter Isotalo",
        ),
        _rec(
            "l",
            "/l/",
            "Alveolar_lateral_approximant.ogg",
            "b/bc",
            "b1978e058755b7da635661119d48223ec67ddeda04237084bac3bc57b3197c35",
            "Peter Isotalo",
        ),
        _rec(
            "m",
            "/m/",
            "Bilabial_nasal.ogg",
            "a/a9",
            "91092606944ea851ffc5c67d485fb26bae8ec5f4adaf86e58a1a7b4bfeb4d9be",
            "Peter Isotalo",
        ),
        _rec(
            "n",
            "/n/",
            "Alveolar_nasal.ogg",
            "2/29",
            "ada5d9e78502373e5e7108beee59d8fd74b88cb0c67798050ebd1df01b4f9c03",
            "Peter Isotalo",
        ),
        _rec(
            "p",
            "/p/",
            "Voiceless_bilabial_plosive.ogg",
            "5/51",
            "8c55179e492eaf141cea6593a54a39ffdf15f79a8986ed73c5b135647ca31d33",
            "Peter Isotalo",
        ),
        _rec(
            "r",
            "/r/",
            "Alveolar_trill.ogg",
            "c/ce",
            "e0030489fd63812e6b3b4f493577b94c936ae00d5181d3d93a6c6657f654e30f",
            "Peter Isotalo",
        ),
        _rec(
            "s",
            "/s/",
            "Voiceless_alveolar_sibilant.ogg",
            "a/ac",
            "d6fc6f7df96735b11671389e7e7fd6cd26bed64780a77c71e1fc8ae5f6a8bec6",
            "Peter Isotalo",
        ),
        _rec(
            "t",
            "/t/",
            "Voiceless_alveolar_plosive.ogg",
            "0/02",
            "b67b7ae2c801ce37bc399c68473341ba6eba1e92e9a828a40583c46594f3d0c6",
            "Peter Isotalo",
        ),
        _rec(
            "v",
            "/v/",
            "Voiced_labiodental_fricative.ogg",
            "8/85",
            "35a898b339b2dc5760604283f59aa955e0f454ae4d63a476724b98c25b9d57c3",
            "Peter Isotalo",
        ),
        _rec(
            "j",
            "/j/",
            "Palatal_approximant.ogg",
            "e/e8",
            "00322f581476e19f8d8291b6804007b632d88cb4ac6be9b90892e874a0903d96",
            "Peter Isotalo",
        ),
        _rec(
            "z",
            "/z/",
            "Voiced_alveolar_sibilant.ogg",
            "c/c0",
            "8bc0a84bd9b3aec19f6aad28227147a8f9324c1238d3fb936d4bd3493a59dee5",
            "Peter Isotalo",
        ),
        # 12 Affricates, Fricatives, Nasals, Approximants & Special Consonants
        _rec(
            "tsh",
            "/tʃ/",
            "Voiceless_palato-alveolar_affricate.ogg",
            "9/97",
            "eae99c8d335d9bf67fea0859aeb9af6a00cf6c527dee7a9e32b7e39268ec39e5",
            "Peter Isotalo",
        ),
        _rec(
            "dzh",
            "/dʒ/",
            "Voiced_palato-alveolar_affricate.ogg",
            "e/e6",
            "6db2c6cd8e2337ac98a0420b86a6d993a1c3e82e1b4b2fda80bca9d5dab7ea43",
            "Octane",
            license_name="Public domain",
            license_url=PUBLIC_DOMAIN_URL,
        ),
        _rec(
            "sh",
            "/ʃ/",
            "Voiceless_palato-alveolar_sibilant.ogg",
            "c/cc",
            "e884d4aa4d091224233132add002c740d0e112ee00a00e08b819d4989bcf7672",
            "Peter Isotalo",
        ),
        _rec(
            "ny",
            "/ɲ/",
            "Palatal_nasal.ogg",
            "4/46",
            "b92817bc388b9afe043c7d92e2a1a0a911ab602edc363e22c33919000de29f17",
            "Peter Isotalo",
        ),
        _rec(
            "ts",
            "/ts/",
            "Voiceless_alveolar_sibilant_affricate.oga",
            "9/9d",
            "96a95c0fa7aecdb5cbe1dd350b76ae51d7d43ee4740fbafc60a3377b2b5fe588",
            "Peter Isotalo",
        ),
        _rec(
            "dz",
            "/dz/",
            "Voiced_alveolar_sibilant_affricate.oga",
            "d/d8",
            "fba41a190dd263a468b2ce9991bb4bf7110636540d3fc43cb5fc00a4ca9bae57",
            "Peter Isotalo",
        ),
        _rec(
            "th",
            "/θ/",
            "Voiceless_dental_fricative.ogg",
            "8/80",
            "4b26723abc71bf8905e0f5b2414f1abc0233f7edf968a095b04a7320fa119b10",
            "Peter Isotalo",
        ),
        _rec(
            "x",
            "/x/",
            "Voiceless_velar_fricative.ogg",
            "0/0f",
            "2ced33c160ef2d3c4b38346d0d2a417feb983c718f27dbc5383d5ac8fafd54eb",
            "Peter Isotalo",
        ),
        _rec(
            "rh",
            "/r̥/",
            "Voiceless_alveolar_trill.ogg",
            "1/1e",
            "f48e2a845297dba878d4e679d7b1ea3de1a76672ad1e2e8820c44e76d15596e1",
            "Rockrunnerthecard",
            license_name="CC0 1.0",
            license_url=CC0_1_URL,
        ),
        _rec(
            "ng",
            "/ŋ/",
            "Velar_nasal.ogg",
            "3/39",
            "6383b1c423d6bc38bf4628a88d768be48a9466f57282194df02ef84c34e09f25",
            "Peter Isotalo",
        ),
        _rec(
            "glottal",
            "/ʔ/",
            "Glottal_stop.ogg",
            "4/4d",
            "31d741584d83bc812bba323ddd3ec462dcd95d9de101990458c15eeda9503863",
            "Peter Isotalo",
        ),
        _rec(
            "w",
            "/w/",
            "Voiced_labio-velar_approximant.ogg",
            "f/f2",
            "070046d6e0b65cb956fc104b294c0abff3004333c1fc1012dcca60c7f77f8fc8",
            "Peter Isotalo",
        ),
    )
}


def validate_license(recording: IpaRecording) -> None:
    """Enforce permissive open license policy (no NC or ND)."""
    upper = recording.license.upper()
    if "NC" in upper or "ND" in upper:
        raise ValueError(f"{recording.filename}: forbidden license {recording.license!r}")
    if recording.license not in ALLOWED_LICENSES:
        raise ValueError(f"{recording.filename}: unapproved license {recording.license!r}")


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def ensure_ipa_recordings(cache_dir: Path = IPA_CACHE_DIR) -> dict[str, Path]:
    """Download (if needed) and SHA-256 verify all pinned Wikimedia IPA files."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}

    for key, rec in IPA_RECORDINGS.items():
        validate_license(rec)
        dest = cache_dir / rec.filename
        if dest.is_file() and _sha256_file(dest) == rec.sha256:
            paths[key] = dest
            continue

        part = dest.with_name(dest.name + ".part")
        last_err: Exception | None = None
        for attempt in range(5):
            try:
                req = urllib.request.Request(
                    rec.download_url,
                    headers={"User-Agent": USER_AGENT},
                )
                with urllib.request.urlopen(req, timeout=30) as resp:
                    payload = resp.read()
                actual = hashlib.sha256(payload).hexdigest()
                if actual != rec.sha256:
                    raise RuntimeError(
                        f"SHA-256 mismatch for {rec.filename}: "
                        f"expected {rec.sha256}, got {actual}"
                    )
                part.write_bytes(payload)
                part.replace(dest)
                last_err = None
                time.sleep(1.2)
                break
            except urllib.error.HTTPError as exc:
                last_err = exc
                if exc.code == 429:
                    wait = int(exc.headers.get("Retry-After", 5 * (attempt + 1)))
                    time.sleep(min(wait, 20))
                    continue
                raise
        if last_err is not None:
            raise RuntimeError(f"Failed to download {rec.filename}: {last_err}") from last_err
        paths[key] = dest

    return paths


def _read_wav_f32_mono(wav_path: Path) -> list[float]:
    data = wav_path.read_bytes()
    pos = 12
    while pos + 8 <= len(data):
        chunk_id = data[pos : pos + 4]
        chunk_size = struct.unpack("<I", data[pos + 4 : pos + 8])[0]
        if chunk_id == b"data":
            raw = data[pos + 8 : pos + 8 + chunk_size]
            count = len(raw) // 4
            return list(struct.unpack(f"<{count}f", raw))
        pos += 8 + chunk_size + (chunk_size & 1)
    raise RuntimeError(f"Missing WAV data chunk in {wav_path}")


def write_wav_f32_mono(
    samples: list[float], wav_path: Path, sample_rate: int = SAMPLE_RATE
) -> None:
    """Write 32-bit IEEE float mono WAV."""
    data_bytes = len(samples) * 4
    header = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF",
        36 + data_bytes,
        b"WAVE",
        b"fmt ",
        16,
        3,  # WAVE_FORMAT_IEEE_FLOAT
        1,  # mono
        sample_rate,
        sample_rate * 4,
        4,
        32,
        b"data",
        data_bytes,
    )
    pcm_bytes = struct.pack(f"<{len(samples)}f", *samples)
    wav_path.write_bytes(header + pcm_bytes)


def decode_ipa_to_pcm_f32(audio_path: Path, sample_rate: int = SAMPLE_RATE) -> list[float]:
    """Decode an .ogg/.oga/.wav IPA recording to 22050 Hz mono float32 PCM."""
    with tempfile.TemporaryDirectory(prefix="lectio-ipa-decode-") as tmp:
        wav_path = Path(tmp) / "decoded.wav"
        if Path(AFCONVERT_BIN).is_file():
            subprocess.run(
                [
                    AFCONVERT_BIN,
                    "-f",
                    "WAVE",
                    "-d",
                    f"LEF32@{sample_rate}",
                    "-c",
                    "1",
                    str(audio_path),
                    str(wav_path),
                ],
                check=True,
            )
            return _read_wav_f32_mono(wav_path)

        ffmpeg_bin = shutil.which("ffmpeg")
        if ffmpeg_bin is not None:
            subprocess.run(
                [
                    ffmpeg_bin,
                    "-y",
                    "-loglevel",
                    "error",
                    "-i",
                    str(audio_path),
                    "-ac",
                    "1",
                    "-ar",
                    str(sample_rate),
                    "-c:a",
                    "pcm_f32le",
                    str(wav_path),
                ],
                check=True,
            )
            return _read_wav_f32_mono(wav_path)

        raise RuntimeError(
            "Neither /usr/bin/afconvert nor ffmpeg is available to decode IPA recordings"
        )


def _trim_silence(samples: list[float], sample_rate: int = SAMPLE_RATE) -> list[float]:
    if not samples:
        return samples
    margin = int((TRIM_MARGIN_MS / 1000.0) * sample_rate)
    start = 0
    while start < len(samples) and abs(samples[start]) < TRIM_THRESHOLD:
        start += 1
    end = len(samples) - 1
    while end > start and abs(samples[end]) < TRIM_THRESHOLD:
        end -= 1
    if start >= end:
        return samples
    return samples[max(0, start - margin) : min(len(samples), end + 1 + margin)]


def _extract_first_utterance(samples: list[float], sample_rate: int = SAMPLE_RATE) -> list[float]:
    """Return the first spoken token when a Wikimedia consonant file has multiple tokens."""
    win = int(sample_rate * 0.01)
    if len(samples) < win * 10:
        return samples
    min_gap_frames = UTTERANCE_GAP_MS // 10
    in_speech = False
    gap_frames = 0
    speech_start = 0
    for frame_idx in range(len(samples) // win):
        offset = frame_idx * win
        window = samples[offset : offset + win]
        rms = math.sqrt(sum(v * v for v in window) / win)
        if rms > UTTERANCE_RMS_THRESHOLD:
            if not in_speech:
                speech_start = frame_idx
                in_speech = True
            gap_frames = 0
        elif in_speech:
            gap_frames += 1
            if gap_frames >= min_gap_frames:
                margin = int((TRIM_MARGIN_MS / 1000.0) * sample_rate)
                s = max(0, speech_start * win - margin)
                e = min(len(samples), (frame_idx - gap_frames + 1) * win + margin)
                return samples[s:e]
    return samples


def _normalize_and_fade(
    samples: list[float],
    sample_rate: int = SAMPLE_RATE,
    fade_ms: int = FADE_MS,
) -> list[float]:
    trimmed = _trim_silence(samples, sample_rate)
    if not trimmed:
        return trimmed
    peak = max(abs(v) for v in trimmed)
    rms = math.sqrt(sum(v * v for v in trimmed) / len(trimmed))
    gain = 1.0
    if rms > 1e-6:
        gain = TARGET_RMS / rms
        if peak * gain > MAX_PEAK:
            gain = MAX_PEAK / peak

    out = [max(-1.0, min(1.0, v * gain)) for v in trimmed]
    fade_samples = min(int((fade_ms / 1000.0) * sample_rate), len(out) // 4)
    for i in range(fade_samples):
        ramp = i / fade_samples
        out[i] *= ramp
        out[len(out) - 1 - i] *= ramp
    return out


def _crossfade_concat(segments: list[list[float]], crossfade_samples: int) -> list[float]:
    if not segments:
        return []
    merged = list(segments[0])
    for seg in segments[1:]:
        if not seg:
            continue
        cf = min(crossfade_samples, len(merged) // 3, len(seg) // 3)
        if cf <= 0:
            merged.extend(seg)
            continue
        overlap_start = len(merged) - cf
        for i in range(cf):
            t = i / cf
            merged[overlap_start + i] = merged[overlap_start + i] * (1.0 - t) + seg[i] * t
        merged.extend(seg[cf:])
    return merged


def build_human_sound_pcm(
    source_keys: tuple[str, ...],
    file_map: dict[str, Path],
    sample_rate: int = SAMPLE_RATE,
) -> list[float]:
    """Decode, optionally splice/crossfade, normalize, and fade human IPA audio."""
    if not source_keys:
        raise ValueError("source_keys must not be empty")

    if len(source_keys) == 1:
        raw = decode_ipa_to_pcm_f32(file_map[source_keys[0]], sample_rate)
        return _normalize_and_fade(raw, sample_rate)

    all_vowels = all(IPA_RECORDINGS[k].is_vowel for k in source_keys)
    segments: list[list[float]] = []
    for key in source_keys:
        rec = IPA_RECORDINGS[key]
        raw = decode_ipa_to_pcm_f32(file_map[key], sample_rate)
        if not rec.is_vowel:
            raw = _extract_first_utterance(raw, sample_rate)
        seg = _normalize_and_fade(raw, sample_rate, fade_ms=8)
        if rec.is_vowel and len(seg) > int(0.42 * sample_rate):
            # Keep diphthong vowel halves crisp (~0.40s each before crossfade).
            seg = _normalize_and_fade(seg[: int(0.40 * sample_rate)], sample_rate, fade_ms=8)
        segments.append(seg)

    cf_ms = VOWEL_CROSSFADE_MS if all_vowels else CLUSTER_CROSSFADE_MS
    merged = _crossfade_concat(segments, int((cf_ms / 1000.0) * sample_rate))
    return _normalize_and_fade(merged, sample_rate)

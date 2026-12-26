"""Generate self-hosted static phonetic audio clips (.m4a) via Neural Piper VITS.

Synthesizes each phonetic legend clip by combining:
  1. The target sound / syllable using the language-specific CC0 Piper voice
     (Latin: ``it_IT-paola-medium``, Greek: ``el_GR-rapunzelina-medium``,
     Hebrew: ``de_DE-thorsten-medium``).
  2. A clean ~220ms pause.
  3. The English explanation (``"as in <word>"``) using a pinned, SHA-256-verified
     CC0 English Piper voice (``en_US-joe-medium``) cached under ``.cache/``.

Biblical phrase clips (``p_*``) are synthesized with their respective language
neural voice using the IPA rules in ``docs/javascripts/tts-phonemizer.js``.

Usage:
    uv run python scripts/generate_audio.py
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import vendor_neural_tts  # noqa: E402

REPO_ROOT = SCRIPT_DIR.parent
AUDIO_DIR = REPO_ROOT / "docs" / "assets" / "audio"
VENDOR_DIR = vendor_neural_tts.VENDOR_DIR
ENGLISH_VOICE_DIR = REPO_ROOT / ".cache" / "neural-tts" / "en_US-joe-medium"
SYNTH_SCRIPT = SCRIPT_DIR / "synthesize_neural_clips.mjs"
AFCONVERT_BIN = "/usr/bin/afconvert"

# Pinned CC0 English Piper voice (OHF-Voice/voice-datasets, CC0; rdh CC0 base).
ENGLISH_VOICE_ID = "en_US-joe-medium"
ENGLISH_VOICE_LICENSE = "CC0"
ENGLISH_VOICE_FILES: dict[str, tuple[str, str]] = {
    "en_US-joe-medium.onnx": (
        "en/en_US/joe/medium/en_US-joe-medium.onnx",
        "abf4b998e34045cbd00eaf050de2de620f81ded6eb8b85a24b022a1c2b3f08d2",
    ),
    "en_US-joe-medium.onnx.json": (
        "en/en_US/joe/medium/en_US-joe-medium.onnx.json",
        "9b91a652090ffa8a49e36569afa9acc8ead2b3a22a950e8e6ca11914f3e85d56",
    ),
    "MODEL_CARD": (
        "en/en_US/joe/medium/MODEL_CARD",
        "4b319248135916e8f5433ce7a9fe5271026b05cb598bab05807b22cb17fd129b",
    ),
}

MIN_CLIP_DURATION_SEC = 1.0
MAX_CLIP_DURATION_SEC = 6.0
MAX_LEGEND_SOUND_DURATION_SEC = 1.2
MIN_CLIP_RMS = 0.03
MIN_CLIP_PEAK = 0.15


@dataclass(frozen=True)
class AudioClip:
    clip_id: str
    kind: str  # "legend" or "phrase"
    sound_voice: str  # "latin", "greek", "hebrew", or "english"
    example_word: str = ""
    sound_ipa: str = ""
    english_text: str = ""
    english_ipa: str = ""
    phrase_text: str = ""
    order: str = "sound_first"  # "sound_first" or "english_first"
    sound_length_scale: float = 1.15
    english_length_scale: float = 1.12


AUDIO_CLIPS: tuple[AudioClip, ...] = (
    # 16 Vowel & Diphthong clips (v_*)
    # Isolated 1-syllable legend sounds use latin (it_IT-paola-medium),
    # hebrew (de_DE-thorsten-medium), or english (en_US-joe-medium) because
    # el_GR-rapunzelina-medium hallucinates on single-syllable inputs while
    # speaking full Greek phrases cleanly (p_greek_john1).
    AudioClip(
        "v_a",
        "legend",
        "latin",
        example_word="father",
        sound_ipa="ˈaː",
        english_text="as in father",
        english_ipa="æz ɪn ˈfɑːðɚ.",
    ),
    AudioClip(
        "v_e",
        "legend",
        "latin",
        example_word="met",
        sound_ipa="ˈeː",
        english_text="as in met",
        english_ipa="æz ɪn mˈɛt.",
    ),
    AudioClip(
        "v_eh",
        "legend",
        "latin",
        example_word="bet",
        sound_ipa="ˈɛ",
        english_text="as in bet",
        english_ipa="æz ɪn bˈɛt.",
    ),
    AudioClip(
        "v_ay",
        "legend",
        "latin",
        example_word="say",
        sound_ipa="ˈeː",
        english_text="as in say",
        english_ipa="æz ɪn sˈeɪ.",
    ),
    AudioClip(
        "v_i",
        "legend",
        "latin",
        example_word="machine",
        sound_ipa="ˈiː",
        english_text="as in machine",
        english_ipa="æz ɪn məʃˈiːn.",
    ),
    AudioClip(
        "v_ee",
        "legend",
        "hebrew",
        example_word="see",
        sound_ipa="ˈiː",
        english_text="as in see",
        english_ipa="æz ɪn sˈiː.",
    ),
    AudioClip(
        "v_o",
        "legend",
        "latin",
        example_word="more",
        sound_ipa="ˈo",
        english_text="as in more",
        english_ipa="æz ɪn mˈɔːɹ.",
    ),
    AudioClip(
        "v_oh",
        "legend",
        "latin",
        example_word="go",
        sound_ipa="ˈoː",
        english_text="as in go",
        english_ipa="æz ɪn ɡˈoʊ.",
    ),
    AudioClip(
        "v_u",
        "legend",
        "latin",
        example_word="too",
        sound_ipa="ˈuː",
        english_text="as in too",
        english_ipa="æz ɪn tˈuː.",
    ),
    AudioClip(
        "v_oo",
        "legend",
        "latin",
        example_word="food",
        sound_ipa="ˈuː",
        english_text="as in food",
        english_ipa="æz ɪn fˈuːd.",
    ),
    AudioClip(
        "v_eye",
        "legend",
        "latin",
        example_word="isle",
        sound_ipa="ˈai",
        english_text="as in isle",
        english_ipa="æz ɪn ˈaɪl.",
    ),
    AudioClip(
        "v_oy",
        "legend",
        "latin",
        example_word="boy",
        sound_ipa="ˈoi",
        english_text="as in boy",
        english_ipa="æz ɪn bˈɔɪ.",
    ),
    AudioClip(
        "v_ow",
        "legend",
        "latin",
        example_word="cow",
        sound_ipa="ˈau",
        english_text="as in cow",
        english_ipa="æz ɪn kˈaʊ.",
    ),
    AudioClip(
        "v_eu",
        "legend",
        "latin",
        example_word="feud",
        sound_ipa="ˈeu",
        english_text="as in feud",
        english_ipa="æz ɪn fjˈuːd.",
    ),
    AudioClip(
        "v_ay_oo",
        "legend",
        "latin",
        example_word="gliding to oo",
        sound_ipa="ˈeːu",
        english_text="long ay gliding to oo",
        english_ipa="lˈɔŋ ˈeɪ ɡlˈaɪdɪŋ tuː ˈuː.",
    ),
    AudioClip(
        "v_wee",
        "legend",
        "latin",
        example_word="queen",
        sound_ipa="ˈui",
        english_text="as in queen",
        english_ipa="æz ɪn kwˈiːn.",
    ),
    # 16 Simple Consonant clips (c_*)
    AudioClip(
        "c_b",
        "legend",
        "latin",
        example_word="book",
        sound_ipa="bˈa",
        english_text="as in book",
        english_ipa="æz ɪn bˈʊk.",
    ),
    AudioClip(
        "c_d",
        "legend",
        "latin",
        example_word="day",
        sound_ipa="dˈa",
        english_text="as in day",
        english_ipa="æz ɪn dˈeɪ.",
    ),
    AudioClip(
        "c_f",
        "legend",
        "latin",
        example_word="fish",
        sound_ipa="fˈa",
        english_text="as in fish",
        english_ipa="æz ɪn fˈɪʃ.",
    ),
    AudioClip(
        "c_g",
        "legend",
        "latin",
        example_word="go",
        sound_ipa="ɡˈa",
        english_text="as in go",
        english_ipa="æz ɪn ɡˈoʊ.",
    ),
    AudioClip(
        "c_h",
        "legend",
        "hebrew",
        example_word="house",
        sound_ipa="hˈa",
        english_text="as in house",
        english_ipa="æz ɪn hˈaʊs.",
    ),
    AudioClip(
        "c_k",
        "legend",
        "latin",
        example_word="king",
        sound_ipa="kˈa",
        english_text="as in king",
        english_ipa="æz ɪn kˈɪŋ.",
    ),
    AudioClip(
        "c_l",
        "legend",
        "latin",
        example_word="light",
        sound_ipa="lˈa",
        english_text="as in light",
        english_ipa="æz ɪn lˈaɪt.",
    ),
    AudioClip(
        "c_m",
        "legend",
        "latin",
        example_word="man",
        sound_ipa="mˈa",
        english_text="as in man",
        english_ipa="æz ɪn mˈæn.",
    ),
    AudioClip(
        "c_n",
        "legend",
        "latin",
        example_word="name",
        sound_ipa="nˈa",
        english_text="as in name",
        english_ipa="æz ɪn nˈeɪm.",
    ),
    AudioClip(
        "c_p",
        "legend",
        "latin",
        example_word="peace",
        sound_ipa="pˈa",
        english_text="as in peace",
        english_ipa="æz ɪn pˈiːs.",
    ),
    AudioClip(
        "c_r",
        "legend",
        "latin",
        example_word="red",
        sound_ipa="rˈa",
        english_text="as in red",
        english_ipa="æz ɪn ɹˈɛd.",
    ),
    AudioClip(
        "c_s",
        "legend",
        "latin",
        example_word="sun",
        sound_ipa="sˈa",
        english_text="as in sun",
        english_ipa="æz ɪn sˈʌn.",
    ),
    AudioClip(
        "c_t",
        "legend",
        "latin",
        example_word="top",
        sound_ipa="tˈa",
        english_text="as in top",
        english_ipa="æz ɪn tˈɑːp.",
    ),
    AudioClip(
        "c_v",
        "legend",
        "hebrew",
        example_word="vine",
        sound_ipa="vˈa",
        english_text="as in vine",
        english_ipa="æz ɪn vˈaɪn.",
    ),
    AudioClip(
        "c_y",
        "legend",
        "hebrew",
        example_word="yes",
        sound_ipa="jˈa",
        english_text="as in yes",
        english_ipa="æz ɪn jˈɛs.",
    ),
    AudioClip(
        "c_z",
        "legend",
        "hebrew",
        example_word="zoo",
        sound_ipa="zˈa",
        english_text="as in zoo",
        english_ipa="æz ɪn zˈuː.",
    ),
    # 18 Digraph / Cluster clips (d_*)
    AudioClip(
        "d_ch",
        "legend",
        "latin",
        example_word="church",
        sound_ipa="tʃˈe",
        english_text="as in church",
        english_ipa="æz ɪn tʃˈɜːtʃ.",
    ),
    AudioClip(
        "d_tch",
        "legend",
        "latin",
        example_word="match",
        sound_ipa="ˈettʃe",
        english_text="as in match",
        english_ipa="æz ɪn mˈætʃ.",
    ),
    AudioClip(
        "d_j",
        "legend",
        "latin",
        example_word="judge",
        sound_ipa="dʒˈe",
        english_text="as in judge",
        english_ipa="æz ɪn dʒˈʌdʒ.",
    ),
    AudioClip(
        "d_sh",
        "legend",
        "latin",
        example_word="ship",
        sound_ipa="ʃˈe",
        english_text="as in ship",
        english_ipa="æz ɪn ʃˈɪp.",
    ),
    AudioClip(
        "d_ksh",
        "legend",
        "latin",
        example_word="bookshop",
        sound_ipa="ekʃˈe",
        english_text="as in bookshop",
        english_ipa="æz ɪn bˈʊkʃɑːp.",
    ),
    AudioClip(
        "d_ny",
        "legend",
        "latin",
        example_word="canyon",
        sound_ipa="ˈaɲa",
        english_text="as in canyon",
        english_ipa="æz ɪn kˈænjən.",
    ),
    AudioClip(
        "d_ts",
        "legend",
        "latin",
        example_word="cats",
        sound_ipa="tsˈa",
        english_text="as in cats",
        english_ipa="æz ɪn kˈæts.",
    ),
    AudioClip(
        "d_dz",
        "legend",
        "latin",
        example_word="adds",
        sound_ipa="dzˈa",
        english_text="as in adds",
        english_ipa="æz ɪn ˈædz.",
    ),
    AudioClip(
        "d_th",
        "legend",
        "english",
        example_word="thin",
        sound_ipa="θˈɑː.",
        english_text="as in thin",
        english_ipa="æz ɪn θˈɪn.",
    ),
    AudioClip(
        "d_kh",
        "legend",
        "hebrew",
        example_word="Bach",
        sound_ipa="ˈax",
        english_text="as in Bach",
        english_ipa="æz ɪn bˈɑːx.",
    ),
    AudioClip(
        "d_ks",
        "legend",
        "latin",
        example_word="box",
        sound_ipa="ksˈa",
        english_text="as in box",
        english_ipa="æz ɪn bˈɑːks.",
    ),
    AudioClip(
        "d_ps",
        "legend",
        "latin",
        example_word="lips",
        sound_ipa="psˈa",
        english_text="as in lips",
        english_ipa="æz ɪn lˈɪps.",
    ),
    AudioClip(
        "d_rh",
        "legend",
        "hebrew",
        example_word="rhythm",
        sound_ipa="hʁˈeː",
        english_text="aspirated r, as in rhythm",
        english_ipa="ˈæspɚeɪtɪd ˈɑːɹ, æz ɪn ɹˈɪðəm.",
    ),
    AudioClip(
        "d_ng_g",
        "legend",
        "hebrew",
        example_word="finger",
        sound_ipa="ˈaŋɡe",
        english_text="as in finger",
        english_ipa="æz ɪn fˈɪŋɡɚ.",
    ),
    AudioClip(
        "d_ng_k",
        "legend",
        "hebrew",
        example_word="think",
        sound_ipa="ˈaŋke",
        english_text="as in think",
        english_ipa="æz ɪn θˈɪŋk.",
    ),
    AudioClip(
        "d_ng_ks",
        "legend",
        "hebrew",
        example_word="sphinx",
        sound_ipa="ˈaŋks",
        english_text="as in sphinx",
        english_ipa="æz ɪn sfˈɪŋks.",
    ),
    AudioClip(
        "d_ng_kh",
        "legend",
        "hebrew",
        example_word="Bach",
        sound_ipa="ˈeŋxo",
        english_text="ng plus guttural kh, as in Bach",
        english_ipa="ˈɛn dʒˈiː plˈʌs ɡˈʌtɚəl xˈɑː, æz ɪn bˈɑːx.",
    ),
    AudioClip(
        "d_glottal",
        "legend",
        "hebrew",
        example_word="uh-oh",
        sound_ipa="ˈaʔa",
        english_text="glottal stop, as in uh-oh",
        english_ipa="ɡlˈɑːtəl stˈɑːp, æz ɪn ˈʌʔoʊ.",
    ),
    # 3 Modifier / Mark clips (m_*)
    AudioClip(
        "m_2x",
        "legend",
        "hebrew",
        example_word="bookkeeper",
        sound_ipa="haʃˈʃa",
        english_text="doubled consonant, as in bookkeeper",
        english_ipa="dˈʌbəld kˈɑːnsənənt, æz ɪn bˈʊkkiːpɚ.",
    ),
    AudioClip(
        "m_furtive_patah",
        "legend",
        "hebrew",
        example_word="ru-akh",
        sound_ipa="ʁˈuax",
        english_text="a sounded before final kh",
        english_ipa="ˈɑː sˈaʊndɪd bɪfˈɔːɹ fˈaɪnəl xˈɑː.",
    ),
    AudioClip(
        "m_stress",
        "legend",
        "latin",
        example_word="diléxit",
        sound_ipa="dilˈeksit.",
        english_text="stressed syllable",
        english_ipa="stɹˈɛst sˈɪləbəl.",
        order="english_first",
    ),
    # 3 Biblical Phrase clips (p_*)
    AudioClip(
        "p_latin_john316",
        "phrase",
        "latin",
        phrase_text="Sic enim Deus diléxit mundum.",
        sound_length_scale=1.15,
    ),
    AudioClip(
        "p_greek_john1",
        "phrase",
        "greek",
        phrase_text="Ἐν ἀρχῇ ἦν ὁ λόγος.",
        sound_length_scale=1.15,
    ),
    AudioClip(
        "p_hebrew_gen1",
        "phrase",
        "hebrew",
        phrase_text="בְּרֵאשִׁית בָּרָא אֱלֹהִים׃",
        sound_length_scale=1.15,
    ),
)

CLIPS_BY_ID: dict[str, AudioClip] = {clip.clip_id: clip for clip in AUDIO_CLIPS}


def ensure_english_voice(voice_dir: Path = ENGLISH_VOICE_DIR) -> Path:
    """Download and SHA-256 verify the pinned CC0 English Piper voice in .cache/."""
    for dest_name, (rel_url, expected_hash) in ENGLISH_VOICE_FILES.items():
        vendor_neural_tts._download_verified_file(
            vendor_neural_tts.PIPER_BASE_URL + rel_url,
            voice_dir / dest_name,
            expected_hash,
        )
    return voice_dir


def _encode_wav_to_m4a(wav_path: Path, m4a_path: Path) -> None:
    if Path(AFCONVERT_BIN).is_file():
        subprocess.run(
            [
                AFCONVERT_BIN,
                "-f",
                "m4af",
                "-d",
                "aac",
                "-c",
                "1",
                "-b",
                "48000",
                str(wav_path),
                str(m4a_path),
            ],
            check=True,
        )
        return

    ffmpeg_bin = shutil.which("ffmpeg")
    if ffmpeg_bin is not None:
        subprocess.run(
            [
                ffmpeg_bin,
                "-y",
                "-loglevel",
                "error",
                "-i",
                str(wav_path),
                "-c:a",
                "aac",
                "-ac",
                "1",
                "-b:a",
                "48k",
                str(m4a_path),
            ],
            check=True,
        )
        return

    raise RuntimeError("Neither /usr/bin/afconvert nor ffmpeg is available for .m4a encoding")


def generate_all(output_dir: Path = AUDIO_DIR) -> tuple[list[Path], list[dict[str, object]]]:
    """Synthesize and encode all neural legend and biblical phrase .m4a clips."""
    vendor_neural_tts.fetch_and_verify(VENDOR_DIR)
    en_dir = ensure_english_voice(ENGLISH_VOICE_DIR)

    node_bin = shutil.which("node")
    if node_bin is None:
        raise RuntimeError("node is required to run Neural Piper ONNX synthesis")

    output_dir.mkdir(parents=True, exist_ok=True)

    manifest = {
        "ort_dir": str(VENDOR_DIR / "ort"),
        "voices": {
            "latin": {
                "model": str(VENDOR_DIR / "voices" / "latin" / "model.onnx"),
                "config": str(VENDOR_DIR / "voices" / "latin" / "model.onnx.json"),
            },
            "greek": {
                "model": str(VENDOR_DIR / "voices" / "greek" / "model.onnx"),
                "config": str(VENDOR_DIR / "voices" / "greek" / "model.onnx.json"),
            },
            "hebrew": {
                "model": str(VENDOR_DIR / "voices" / "hebrew" / "model.onnx"),
                "config": str(VENDOR_DIR / "voices" / "hebrew" / "model.onnx.json"),
            },
            "english": {
                "model": str(en_dir / "en_US-joe-medium.onnx"),
                "config": str(en_dir / "en_US-joe-medium.onnx.json"),
            },
        },
        "clips": [asdict(clip) for clip in AUDIO_CLIPS],
    }

    generated: list[Path] = []
    with tempfile.TemporaryDirectory(prefix="lectio-neural-audio-") as tmp:
        tmp_dir = Path(tmp)
        manifest_path = tmp_dir / "manifest.json"
        wav_dir = tmp_dir / "wavs"
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")

        result = subprocess.run(
            [node_bin, str(SYNTH_SCRIPT), str(manifest_path), str(wav_dir)],
            check=True,
            capture_output=True,
            text=True,
        )
        metrics: list[dict[str, object]] = json.loads(result.stdout)

        for entry in metrics:
            clip_id = str(entry["clip_id"])
            kind = str(entry.get("kind", ""))
            duration_sec = float(entry["duration_sec"])
            sound_dur = entry.get("sound_duration_sec")
            rms = float(entry["rms"])
            peak = float(entry["peak"])
            if not (MIN_CLIP_DURATION_SEC <= duration_sec <= MAX_CLIP_DURATION_SEC):
                raise RuntimeError(
                    f"Clip {clip_id} duration {duration_sec}s outside "
                    f"[{MIN_CLIP_DURATION_SEC}, {MAX_CLIP_DURATION_SEC}]s"
                )
            if (
                kind == "legend"
                and sound_dur is not None
                and float(sound_dur) > MAX_LEGEND_SOUND_DURATION_SEC
            ):
                raise RuntimeError(
                    f"Legend clip {clip_id} sound duration {sound_dur}s exceeds "
                    f"{MAX_LEGEND_SOUND_DURATION_SEC}s (possible VITS hallucination)"
                )
            if rms < MIN_CLIP_RMS or peak < MIN_CLIP_PEAK:
                raise RuntimeError(
                    f"Clip {clip_id} audio too quiet (rms={rms}, peak={peak})"
                )

            wav_path = wav_dir / f"{clip_id}.wav"
            m4a_path = output_dir / f"{clip_id}.m4a"
            _encode_wav_to_m4a(wav_path, m4a_path)
            generated.append(m4a_path)

    return generated, metrics


def main() -> None:
    paths, metrics = generate_all()
    total_bytes = sum(p.stat().st_size for p in paths)
    min_dur = min(float(m["duration_sec"]) for m in metrics)
    max_dur = max(float(m["duration_sec"]) for m in metrics)
    min_rms = min(float(m["rms"]) for m in metrics)
    print(
        f"Generated {len(paths)} neural clips in {AUDIO_DIR} "
        f"({total_bytes:,} bytes total; dur={min_dur:.2f}s–{max_dur:.2f}s; min_rms={min_rms:.4f})"
    )


if __name__ == "__main__":
    main()

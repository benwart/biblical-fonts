"""Generate self-hosted static phonetic audio clips (.m4a) via macOS say + afconvert.

Usage:
    uv run python scripts/generate_audio.py
"""

from __future__ import annotations

import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
AUDIO_DIR = REPO_ROOT / "docs" / "assets" / "audio"
SAY_BIN = "/usr/bin/say"
AFCONVERT_BIN = "/usr/bin/afconvert"
FALLBACK_VOICE = "Samantha"


@dataclass(frozen=True)
class AudioClip:
    clip_id: str
    text: str
    voice: str = "Samantha"
    rate: int = 155


AUDIO_CLIPS: tuple[AudioClip, ...] = (
    # 16 Vowel & Diphthong clips (v_*)
    AudioClip("v_a", "ah, as in father"),
    AudioClip("v_e", "eh, as in bet"),
    AudioClip("v_eh", "eh, as in met"),
    AudioClip("v_ay", "ay, as in they"),
    AudioClip("v_i", "ee, as in machine"),
    AudioClip("v_ee", "ee, as in see"),
    AudioClip("v_o", "aw, as in cloth"),
    AudioClip("v_oh", "oh, as in note"),
    AudioClip("v_u", "oo, as in flute"),
    AudioClip("v_oo", "oo, as in food"),
    AudioClip("v_eye", "eye, as in aisle"),
    AudioClip("v_oy", "oy, as in oil"),
    AudioClip("v_ow", "ow, as in house"),
    AudioClip("v_eu", "eh-oo, as in feud"),
    AudioClip("v_ay_oo", "ay-oo, long eh plus oo"),
    AudioClip("v_wee", "wee, as in suite"),
    # 16 Simple Consonant clips (c_*)
    AudioClip("c_b", "b, as in book"),
    AudioClip("c_d", "d, as in day"),
    AudioClip("c_f", "f, as in faith"),
    AudioClip("c_g", "g, as in go"),
    AudioClip("c_h", "h, as in house"),
    AudioClip("c_k", "k, as in king"),
    AudioClip("c_l", "l, as in light"),
    AudioClip("c_m", "m, as in mercy"),
    AudioClip("c_n", "n, as in name"),
    AudioClip("c_p", "p, as in peace"),
    AudioClip("c_r", "r, as in road"),
    AudioClip("c_s", "s, as in sun"),
    AudioClip("c_t", "t, as in truth"),
    AudioClip("c_v", "v, as in vine"),
    AudioClip("c_y", "y, as in yes"),
    AudioClip("c_z", "z, as in zeal"),
    # 18 Digraph / Cluster clips (d_*)
    AudioClip("d_ch", "ch, as in church"),
    AudioClip("d_tch", "tch, as in match"),
    AudioClip("d_j", "j, as in joy"),
    AudioClip("d_sh", "sh, as in shine"),
    AudioClip("d_ksh", "ksh, as in bookshop"),
    AudioClip("d_ny", "ny, as in canyon"),
    AudioClip("d_ts", "ts, as in cats"),
    AudioClip("d_dz", "dz, as in adds"),
    AudioClip("d_th", "th, as in thin"),
    AudioClip("d_kh", "kh, as in Bach"),
    AudioClip("d_ks", "ks, as in box"),
    AudioClip("d_ps", "ps, as in lips"),
    AudioClip("d_rh", "rh, as in rhythm"),
    AudioClip("d_ng_g", "ng-g, as in finger"),
    AudioClip("d_ng_k", "ng-k, as in think"),
    AudioClip("d_ng_ks", "ng-ks, as in lynx"),
    AudioClip("d_ng_kh", "ng-kh, as in inkhorn"),
    AudioClip("d_glottal", "glottal stop, as in uh-oh"),
    # 3 Modifier / Mark clips (m_*)
    AudioClip("m_2x", "doubled consonant, as in bookkeeper"),
    AudioClip("m_furtive_patah", "roo-akh, a sounded before final kh"),
    AudioClip("m_stress", "stressed syllable, dee-lek-sit"),
    # 3 Biblical Phrase clips (p_*)
    AudioClip(
        "p_latin_john316",
        "Sic enim Deus dilexit mundum",
        voice="Alice",
        rate=150,
    ),
    AudioClip(
        "p_greek_john1",
        "En ark-hay ayn ho lo-gos",
        voice="Samantha",
        rate=145,
    ),
    AudioClip(
        "p_hebrew_gen1",
        "בְּרֵאשִׁית בָּרָא אֱלֹהִים",
        voice="Carmit",
        rate=145,
    ),
)


def installed_voices() -> set[str]:
    result = subprocess.run(
        [SAY_BIN, "-v", "?"],
        check=True,
        capture_output=True,
        text=True,
    )
    voices: set[str] = set()
    for line in result.stdout.splitlines():
        if not line.strip():
            continue
        # Lines look like: "Alice               it_IT    # ..." or
        # "Samantha (English (US)) en_US    # ..."
        name = line.split("#", 1)[0].strip()
        if not name:
            continue
        base_name = name.split("(", 1)[0].strip().split()[0]
        voices.add(base_name)
    return voices


def resolve_voice(requested: str, available: set[str]) -> str:
    if requested in available:
        return requested
    return FALLBACK_VOICE


def generate_all(output_dir: Path = AUDIO_DIR) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    available = installed_voices()
    generated: list[Path] = []

    with tempfile.TemporaryDirectory(prefix="lectio-audio-") as tmp:
        tmp_dir = Path(tmp)
        for clip in AUDIO_CLIPS:
            voice = resolve_voice(clip.voice, available)
            aiff_path = tmp_dir / f"{clip.clip_id}.aiff"
            m4a_path = output_dir / f"{clip.clip_id}.m4a"

            subprocess.run(
                [SAY_BIN, "-v", voice, "-r", str(clip.rate), "-o", str(aiff_path), clip.text],
                check=True,
            )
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
                    str(aiff_path),
                    str(m4a_path),
                ],
                check=True,
            )
            generated.append(m4a_path)

    return generated


def main() -> None:
    paths = generate_all()
    total_bytes = sum(p.stat().st_size for p in paths)
    print(f"Generated {len(paths)} clips in {AUDIO_DIR} ({total_bytes:,} bytes total)")


if __name__ == "__main__":
    main()

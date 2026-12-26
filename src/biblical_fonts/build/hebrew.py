"""CLI entry point to build Lectio Hebrew (.ttf, .woff2, OFL-Hebrew.txt, docs asset)."""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path

from fontTools.ttLib import TTFont

from biblical_fonts.build.hebrew_colr import build_hebrew_cue_glyphs_and_color_tables
from biblical_fonts.build.hebrew_fea import collect_hebrew_glyph_specs, compile_hebrew_fea
from biblical_fonts.build.monochrome import build_monochrome_font
from biblical_fonts.build.naming import (
    LECTIO_FONT_REVISION,
    LECTIO_VENDOR_ID,
    WIN_EN_US_LANG_ID,
    WIN_PLATFORM_ID,
    WIN_UNICODE_BMP_ENC_ID,
    assert_no_reserved_font_name,
)
from biblical_fonts.build.upstream import ensure_upstream_font
from biblical_fonts.specs.loader import load_rules

FONT_STEM = "LectioHebrew-Regular"
MONO_FONT_STEM = "LectioHebrewMono-Regular"
MONO_FAMILY_NAME = "Lectio Hebrew Mono"

NOTO_SERIF_HEBREW_URL = (
    "https://raw.githubusercontent.com/notofonts/notofonts.github.io/"
    "6b0bf2b1124f89f968ef7fb6ce2271288d10ef76/fonts/NotoSerifHebrew/"
    "hinted/ttf/NotoSerifHebrew-Regular.ttf"
)
NOTO_SERIF_HEBREW_SHA256 = (
    "dfd5a6aefe97a99f68fe43388342913d50bb9fbf6d3afc4d2c7725661bc4a2b1"
)
NOTO_SERIF_HEBREW_CACHE_RELPATH = Path(".cache/upstream/NotoSerifHebrew-Regular.ttf")

LECTIO_HEBREW_NAME_RECORDS: dict[int, str] = {
    0: (
        "Copyright 2022 The Hebrew Project Authors; Copyright 2026 Lectio Fonts Contributors. "
        "Licensed under SIL OFL 1.1."
    ),
    1: "Lectio Hebrew",
    2: "Regular",
    3: "0.100;LECT;LectioHebrew-Regular",
    4: "Lectio Hebrew Regular",
    5: "Version 0.100",
    6: "LectioHebrew-Regular",
    8: "Lectio Fonts",
    9: "Lectio Fonts Contributors",
    11: "https://github.com/benwart/biblical-fonts",
    12: "https://github.com/benwart/biblical-fonts",
    13: "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
    14: "https://openfontlicense.org",
}


@dataclass(frozen=True)
class HebrewBuildArtifacts:
    ttf_path: Path
    woff2_path: Path
    ofl_path: Path
    docs_woff2_path: Path
    mono_ttf_path: Path
    mono_woff2_path: Path
    docs_mono_woff2_path: Path


def find_repo_root() -> Path:
    """Locate repository root containing specs/hebrew/rules.yaml."""
    candidate = Path(__file__).resolve().parents[3]
    if (candidate / "specs" / "hebrew" / "rules.yaml").exists():
        return candidate
    return Path.cwd()


def apply_lectio_hebrew_naming(font: TTFont) -> None:
    """Strip upstream Noto/Monotype strings and set Lectio Hebrew metadata tables."""
    name_table = font["name"]
    name_table.names = []
    for name_id, value in LECTIO_HEBREW_NAME_RECORDS.items():
        name_table.setName(
            value,
            name_id,
            WIN_PLATFORM_ID,
            WIN_UNICODE_BMP_ENC_ID,
            WIN_EN_US_LANG_ID,
        )

    font["OS/2"].achVendID = LECTIO_VENDOR_ID
    font["head"].fontRevision = LECTIO_FONT_REVISION

    if "DSIG" in font:
        del font["DSIG"]

    assert_no_reserved_font_name(font, reserved="noto")
    assert_no_reserved_font_name(font, reserved="monotype")
    assert_no_reserved_font_name(font, reserved="source")


def build_hebrew_font(repo_root: Path | None = None) -> HebrewBuildArtifacts:
    """Build LectioHebrew-Regular.ttf and .woff2 from pinned Noto Serif Hebrew + specs."""
    root = repo_root or find_repo_root()
    rules = load_rules(root / "specs" / "hebrew" / "rules.yaml")
    upstream_ttf = ensure_upstream_font(
        root,
        url=NOTO_SERIF_HEBREW_URL,
        expected_sha256=NOTO_SERIF_HEBREW_SHA256,
        cache_relpath=NOTO_SERIF_HEBREW_CACHE_RELPATH,
    )
    latin_ttf = ensure_upstream_font(root)

    font = TTFont(upstream_ttf)
    specs = collect_hebrew_glyph_specs(font)
    with TTFont(latin_ttf) as latin_font:
        build_hebrew_cue_glyphs_and_color_tables(font, specs, latin_font)
    compile_hebrew_fea(font, rules)
    apply_lectio_hebrew_naming(font)

    dist_dir = root / "dist"
    dist_dir.mkdir(parents=True, exist_ok=True)
    ttf_path = dist_dir / f"{FONT_STEM}.ttf"
    woff2_path = dist_dir / f"{FONT_STEM}.woff2"
    ofl_path = dist_dir / "OFL-Hebrew.txt"

    font.flavor = None
    font.save(ttf_path)

    woff2_font = TTFont(ttf_path)
    woff2_font.flavor = "woff2"
    woff2_font.save(woff2_path)
    woff2_font.close()
    font.close()

    shutil.copy2(root / "fonts" / "hebrew" / "OFL.txt", ofl_path)

    docs_fonts_dir = root / "docs" / "assets" / "fonts"
    docs_fonts_dir.mkdir(parents=True, exist_ok=True)
    docs_woff2_path = docs_fonts_dir / f"{FONT_STEM}.woff2"
    shutil.copy2(woff2_path, docs_woff2_path)

    mono_ttf_path = dist_dir / f"{MONO_FONT_STEM}.ttf"
    mono_woff2_path = dist_dir / f"{MONO_FONT_STEM}.woff2"
    build_monochrome_font(
        ttf_path,
        mono_ttf_path,
        mono_woff2_path,
        family_name=MONO_FAMILY_NAME,
        postscript_name=MONO_FONT_STEM,
    )
    docs_mono_woff2_path = docs_fonts_dir / f"{MONO_FONT_STEM}.woff2"
    shutil.copy2(mono_woff2_path, docs_mono_woff2_path)

    return HebrewBuildArtifacts(
        ttf_path=ttf_path,
        woff2_path=woff2_path,
        ofl_path=ofl_path,
        docs_woff2_path=docs_woff2_path,
        mono_ttf_path=mono_ttf_path,
        mono_woff2_path=mono_woff2_path,
        docs_mono_woff2_path=docs_mono_woff2_path,
    )


def main() -> None:
    artifacts = build_hebrew_font()
    print(
        f"Built {artifacts.ttf_path} ({artifacts.ttf_path.stat().st_size:,} bytes), "
        f"{artifacts.woff2_path} ({artifacts.woff2_path.stat().st_size:,} bytes), "
        f"{artifacts.mono_ttf_path} ({artifacts.mono_ttf_path.stat().st_size:,} bytes), "
        f"and {artifacts.mono_woff2_path} ({artifacts.mono_woff2_path.stat().st_size:,} bytes)"
    )


if __name__ == "__main__":
    main()

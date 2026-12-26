"""CLI entry point to build Lectio Greek (.ttf, .woff2, OFL-Greek.txt, docs asset)."""

from __future__ import annotations

import shutil
import urllib.request
import zipfile
from dataclasses import dataclass
from pathlib import Path

from fontTools.ttLib import TTFont

from biblical_fonts.build.greek_colr import build_greek_cue_glyphs_and_color_tables
from biblical_fonts.build.greek_fea import collect_greek_glyph_specs, compile_greek_fea
from biblical_fonts.build.monochrome import build_monochrome_font
from biblical_fonts.build.naming import (
    LECTIO_FONT_REVISION,
    LECTIO_VENDOR_ID,
    WIN_EN_US_LANG_ID,
    WIN_PLATFORM_ID,
    WIN_UNICODE_BMP_ENC_ID,
    assert_no_reserved_font_name,
)
from biblical_fonts.build.upstream import verify_sha256
from biblical_fonts.specs.loader import load_rules

FONT_STEM = "LectioGreek-Regular"
MONO_FONT_STEM = "LectioGreekMono-Regular"
MONO_FAMILY_NAME = "Lectio Greek Mono"

GENTIUM_ZIP_URL = (
    "https://github.com/silnrsi/font-gentium/releases/download/v7.000/Gentium-7.000.zip"
)
GENTIUM_ZIP_SHA256 = "313e64963ba27851356060a725d36ce01680e5c5c63f46e4b40f15741c043e21"
GENTIUM_ZIP_MEMBER = "Gentium-7.000/Gentium-Regular.ttf"
GENTIUM_TTF_SHA256 = "158d89548ef28f62abfc2921878fa253b833111e8d3932da7f501daef6d0eccf"

DEFAULT_GENTIUM_ZIP_RELPATH = Path(".cache/upstream/Gentium-7.000.zip")
DEFAULT_GENTIUM_TTF_RELPATH = Path(".cache/upstream/Gentium-Regular.ttf")

LECTIO_GREEK_NAME_RECORDS: dict[int, str] = {
    0: (
        "Copyright 2026 Lectio Fonts Contributors. "
        "See OFL-Greek.txt for complete upstream copyright notice."
    ),
    1: "Lectio Greek",
    2: "Regular",
    3: "0.100;LECT;LectioGreek-Regular",
    4: "Lectio Greek Regular",
    5: "Version 0.100",
    6: "LectioGreek-Regular",
    8: "Lectio Fonts",
    9: "Lectio Fonts Contributors",
    11: "https://github.com/benwart/biblical-fonts",
    12: "https://github.com/benwart/biblical-fonts",
    13: "This Font Software is licensed under the Open Font License, Version 1.1 (OFL-1.1).",
    14: "https://openfontlicense.org",
}


@dataclass(frozen=True)
class GreekBuildArtifacts:
    ttf_path: Path
    woff2_path: Path
    ofl_path: Path
    docs_woff2_path: Path
    mono_ttf_path: Path
    mono_woff2_path: Path
    docs_mono_woff2_path: Path


def find_repo_root() -> Path:
    """Locate repository root containing specs/greek/rules.yaml."""
    candidate = Path(__file__).resolve().parents[3]
    if (candidate / "specs" / "greek" / "rules.yaml").exists():
        return candidate
    return Path.cwd()


def ensure_gentium_font(repo_root: Path) -> Path:
    """Return verified path to cached Gentium-Regular.ttf, downloading & extracting if absent."""
    ttf_path = repo_root / DEFAULT_GENTIUM_TTF_RELPATH
    if ttf_path.exists():
        verify_sha256(ttf_path, GENTIUM_TTF_SHA256)
        return ttf_path

    zip_path = repo_root / DEFAULT_GENTIUM_ZIP_RELPATH
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    if zip_path.exists():
        verify_sha256(zip_path, GENTIUM_ZIP_SHA256)
    else:
        tmp_zip = zip_path.with_suffix(".zip.tmp")
        try:
            with urllib.request.urlopen(GENTIUM_ZIP_URL, timeout=60) as response:
                tmp_zip.write_bytes(response.read())
            verify_sha256(tmp_zip, GENTIUM_ZIP_SHA256)
            tmp_zip.replace(zip_path)
        except Exception:
            if tmp_zip.exists():
                tmp_zip.unlink()
            raise

    tmp_ttf = ttf_path.with_suffix(".ttf.tmp")
    try:
        with zipfile.ZipFile(zip_path) as archive:
            data = archive.read(GENTIUM_ZIP_MEMBER)
        tmp_ttf.write_bytes(data)
        verify_sha256(tmp_ttf, GENTIUM_TTF_SHA256)
        tmp_ttf.replace(ttf_path)
    except Exception:
        if tmp_ttf.exists():
            tmp_ttf.unlink()
        raise
    return ttf_path


def apply_lectio_greek_naming(font: TTFont) -> None:
    """Strip upstream RFNs ('Gentium', 'SIL') and set Lectio Greek metadata tables."""
    name_table = font["name"]
    name_table.names = []
    for name_id, value in LECTIO_GREEK_NAME_RECORDS.items():
        name_table.setName(
            value,
            name_id,
            WIN_PLATFORM_ID,
            WIN_UNICODE_BMP_ENC_ID,
            WIN_EN_US_LANG_ID,
        )

    font["OS/2"].achVendID = LECTIO_VENDOR_ID
    font["OS/2"].version = max(font["OS/2"].version, 4)
    font["OS/2"].fsSelection |= 1 << 7  # USE_TYPO_METRICS
    font["head"].fontRevision = LECTIO_FONT_REVISION

    for table_tag in ("DSIG", "Silt"):
        if table_tag in font:
            del font[table_tag]

    assert_no_reserved_font_name(font, reserved="gentium")
    assert_no_reserved_font_name(font, reserved="sil")


def build_greek_font(repo_root: Path | None = None) -> GreekBuildArtifacts:
    """Build LectioGreek-Regular.ttf and .woff2 from pinned Gentium v7 + specs."""
    root = repo_root or find_repo_root()
    rules = load_rules(root / "specs" / "greek" / "rules.yaml")
    upstream_ttf = ensure_gentium_font(root)

    font = TTFont(upstream_ttf)
    specs = collect_greek_glyph_specs(font, rules)
    build_greek_cue_glyphs_and_color_tables(font, specs)
    compile_greek_fea(font, rules)
    apply_lectio_greek_naming(font)

    dist_dir = root / "dist"
    dist_dir.mkdir(parents=True, exist_ok=True)
    ttf_path = dist_dir / f"{FONT_STEM}.ttf"
    woff2_path = dist_dir / f"{FONT_STEM}.woff2"
    ofl_path = dist_dir / "OFL-Greek.txt"

    font.flavor = None
    font.save(ttf_path)

    woff2_font = TTFont(ttf_path)
    woff2_font.flavor = "woff2"
    woff2_font.save(woff2_path)
    woff2_font.close()
    font.close()

    shutil.copy2(root / "fonts" / "greek" / "OFL.txt", ofl_path)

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

    return GreekBuildArtifacts(
        ttf_path=ttf_path,
        woff2_path=woff2_path,
        ofl_path=ofl_path,
        docs_woff2_path=docs_woff2_path,
        mono_ttf_path=mono_ttf_path,
        mono_woff2_path=mono_woff2_path,
        docs_mono_woff2_path=docs_mono_woff2_path,
    )


def main() -> None:
    artifacts = build_greek_font()
    print(
        f"Built {artifacts.ttf_path} ({artifacts.ttf_path.stat().st_size:,} bytes), "
        f"{artifacts.woff2_path} ({artifacts.woff2_path.stat().st_size:,} bytes), "
        f"{artifacts.mono_ttf_path} ({artifacts.mono_ttf_path.stat().st_size:,} bytes), "
        f"and {artifacts.mono_woff2_path} ({artifacts.mono_woff2_path.stat().st_size:,} bytes)"
    )


if __name__ == "__main__":
    main()

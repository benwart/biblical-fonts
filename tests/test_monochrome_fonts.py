"""Tests for single-color (monochrome) Lectio TTF/WOFF2 variants and release packaging."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import pytest
import uharfbuzz as hb
from fontTools.ttLib import TTFont

from biblical_fonts.build.naming import (
    WIN_EN_US_LANG_ID,
    WIN_PLATFORM_ID,
    WIN_UNICODE_BMP_ENC_ID,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
DIST_DIR = REPO_ROOT / "dist"
DOCS_FONTS_DIR = REPO_ROOT / "docs" / "assets" / "fonts"
RELEASE_YML = REPO_ROOT / ".github" / "workflows" / "release.yml"
RELEASERC_JSON = REPO_ROOT / ".releaserc.json"


@dataclass(frozen=True)
class MonoFontCase:
    language: str
    color_stem: str
    mono_stem: str
    mono_family: str
    sample_text: str
    annotated_probe_text: str
    annotated_glyph_hint: str


MONO_CASES: tuple[MonoFontCase, ...] = (
    MonoFontCase(
        language="latin",
        color_stem="LectioLatin-Regular",
        mono_stem="LectioLatinMono-Regular",
        mono_family="Lectio Latin Mono",
        sample_text="Sic enim Deus diléxit mundum, ut Fílium suum unigénitum daret.",
        annotated_probe_text="caelum",
        annotated_glyph_hint=".c_ch",
    ),
    MonoFontCase(
        language="greek",
        color_stem="LectioGreek-Regular",
        mono_stem="LectioGreekMono-Regular",
        mono_family="Lectio Greek Mono",
        sample_text="Οὕτως γὰρ ἠγάπησεν ὁ θεὸς τὸν κόσμον, ὥστε τὸν υἱὸν τὸν μονογενῆ ἔδωκεν",
        annotated_probe_text="ἀγάπη",
        annotated_glyph_hint=".base_alpha",
    ),
    MonoFontCase(
        language="hebrew",
        color_stem="LectioHebrew-Regular",
        mono_stem="LectioHebrewMono-Regular",
        mono_family="Lectio Hebrew Mono",
        sample_text="בְּרֵאשִׁ֖ית בָּרָ֣א אֱלֹהִ֑ים אֵ֥ת הַשָּׁמַ֖יִם וְאֵ֥ת הָאָֽרֶץ׃",
        annotated_probe_text="בְּרֵאשִׁית",
        annotated_glyph_hint=".begadkefat_hard_b",
    ),
)


def _win_name(font: TTFont, name_id: int) -> str:
    rec = font["name"].getName(
        name_id, WIN_PLATFORM_ID, WIN_UNICODE_BMP_ENC_ID, WIN_EN_US_LANG_ID
    )
    assert rec is not None, f"Missing Windows en-US nameID {name_id}"
    return rec.toUnicode()


def _shape_detailed(
    ttf_path: Path,
    text: str,
) -> list[tuple[int, str, int, int, int, int]]:
    blob = hb.Blob.from_file_path(str(ttf_path))
    face = hb.Face(blob)
    font = hb.Font(face)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"calt": True, "ccmp": True})
    return [
        (
            info.cluster,
            font.glyph_to_string(info.codepoint),
            pos.x_advance,
            pos.y_advance,
            pos.x_offset,
            pos.y_offset,
        )
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions, strict=True)
    ]


@pytest.mark.parametrize("case", MONO_CASES, ids=lambda c: c.language)
def test_monochrome_files_exist(case: MonoFontCase) -> None:
    mono_ttf = DIST_DIR / f"{case.mono_stem}.ttf"
    mono_woff2 = DIST_DIR / f"{case.mono_stem}.woff2"
    docs_woff2 = DOCS_FONTS_DIR / f"{case.mono_stem}.woff2"

    assert mono_ttf.is_file() and mono_ttf.stat().st_size > 0
    assert mono_woff2.is_file() and mono_woff2.stat().st_size > 0
    assert docs_woff2.is_file() and docs_woff2.stat().st_size > 0


@pytest.mark.parametrize("case", MONO_CASES, ids=lambda c: c.language)
def test_monochrome_fonts_have_no_colr_or_cpal(case: MonoFontCase) -> None:
    for path in (
        DIST_DIR / f"{case.mono_stem}.ttf",
        DIST_DIR / f"{case.mono_stem}.woff2",
    ):
        with TTFont(path) as font:
            assert "COLR" not in font, f"COLR table must be absent from {path}"
            assert "CPAL" not in font, f"CPAL table must be absent from {path}"


@pytest.mark.parametrize("case", MONO_CASES, ids=lambda c: c.language)
def test_monochrome_name_table_distinct_and_preserves_ofl(case: MonoFontCase) -> None:
    color_ttf = DIST_DIR / f"{case.color_stem}.ttf"
    mono_ttf = DIST_DIR / f"{case.mono_stem}.ttf"

    with TTFont(color_ttf) as color_font, TTFont(mono_ttf) as mono_font:
        assert _win_name(mono_font, 1) == case.mono_family
        assert _win_name(mono_font, 4) == f"{case.mono_family} Regular"
        assert _win_name(mono_font, 6) == case.mono_stem
        assert _win_name(mono_font, 16) == case.mono_family
        assert _win_name(mono_font, 17) == "Regular"
        assert case.mono_stem in _win_name(mono_font, 3)

        assert _win_name(mono_font, 1) != _win_name(color_font, 1)
        assert _win_name(mono_font, 6) != _win_name(color_font, 6)

        # Preserve upstream copyright and OFL license records
        for preserved_id in (0, 8, 9, 11, 12, 13, 14):
            assert _win_name(mono_font, preserved_id) == _win_name(color_font, preserved_id)


@pytest.mark.parametrize("case", MONO_CASES, ids=lambda c: c.language)
def test_monochrome_colr_glyphs_flattened_into_simple_glyf_outlines(
    case: MonoFontCase,
) -> None:
    color_ttf = DIST_DIR / f"{case.color_stem}.ttf"
    mono_ttf = DIST_DIR / f"{case.mono_stem}.ttf"

    with TTFont(color_ttf) as color_font, TTFont(mono_ttf) as mono_font:
        colr_layers = color_font["COLR"].ColorLayers
        assert len(colr_layers) > 0

        mono_glyf = mono_font["glyf"]
        color_hmtx = color_font["hmtx"]
        mono_hmtx = mono_font["hmtx"]

        annotated_checked = 0
        for glyph_name, layers in colr_layers.items():
            mono_glyph = mono_glyf[glyph_name]
            assert not mono_glyph.isComposite(), (
                f"{glyph_name} in {case.mono_stem} must be decomposed simple outline"
            )
            assert mono_glyph.numberOfContours > 0, (
                f"{glyph_name} in {case.mono_stem} has empty flattened outline"
            )
            assert mono_hmtx[glyph_name][0] == color_hmtx[glyph_name][0], (
                f"Advance width mismatch on {glyph_name} in {case.mono_stem}"
            )

            layer_names = [layer.name for layer in layers]
            if any(name.startswith("cue.") for name in layer_names):
                base_name = layer_names[0]
                base_glyph = mono_glyf[base_name]
                if not base_glyph.isComposite() and base_glyph.numberOfContours > 0:
                    assert mono_glyph.numberOfContours > base_glyph.numberOfContours, (
                        f"Annotated glyph {glyph_name} should have more contours than "
                        f"bare base {base_name}"
                    )
                    annotated_checked += 1

        assert annotated_checked > 0

        # Verify a concrete shaped annotated glyph has merged cue contours
        shaped = _shape_detailed(mono_ttf, case.annotated_probe_text)
        matched = [gname for _, gname, *_ in shaped if case.annotated_glyph_hint in gname]
        assert matched, (
            f"Expected glyph containing {case.annotated_glyph_hint!r} when shaping "
            f"{case.annotated_probe_text!r}, got {[g for _, g, *_ in shaped]}"
        )
        probe_glyph_name = matched[0]
        base_glyph_name = colr_layers[probe_glyph_name][0].name
        assert (
            mono_glyf[probe_glyph_name].numberOfContours
            > mono_glyf[base_glyph_name].numberOfContours
        )


@pytest.mark.parametrize("case", MONO_CASES, ids=lambda c: c.language)
def test_monochrome_shaping_matches_color_font(case: MonoFontCase) -> None:
    color_ttf = DIST_DIR / f"{case.color_stem}.ttf"
    mono_ttf = DIST_DIR / f"{case.mono_stem}.ttf"

    color_shaped = _shape_detailed(color_ttf, case.sample_text)
    mono_shaped = _shape_detailed(mono_ttf, case.sample_text)
    assert mono_shaped == color_shaped


def test_release_workflow_and_releaserc_package_all_color_and_mono_fonts() -> None:
    workflow = RELEASE_YML.read_text(encoding="utf-8")
    releaserc = json.loads(RELEASERC_JSON.read_text(encoding="utf-8"))
    github_plugin = next(
        cfg for name, cfg in releaserc["plugins"] if name == "@semantic-release/github"
    )
    asset_paths = {entry["path"] for entry in github_plugin["assets"]}

    all_font_files = [
        "LectioLatin-Regular.ttf",
        "LectioLatin-Regular.woff2",
        "LectioLatinMono-Regular.ttf",
        "LectioLatinMono-Regular.woff2",
        "LectioGreek-Regular.ttf",
        "LectioGreek-Regular.woff2",
        "LectioGreekMono-Regular.ttf",
        "LectioGreekMono-Regular.woff2",
        "LectioHebrew-Regular.ttf",
        "LectioHebrew-Regular.woff2",
        "LectioHebrewMono-Regular.ttf",
        "LectioHebrewMono-Regular.woff2",
    ]

    for filename in all_font_files:
        # Appears in cp, per-language zip, all-fonts zip, and sha256sum
        assert workflow.count(filename) >= 4, (
            f"{filename} expected >=4 occurrences in release.yml "
            f"(cp, per-lang zip, all zip, sha256sum)"
        )
        assert f"release-assets/{filename}" in asset_paths, (
            f"release-assets/{filename} missing from .releaserc.json"
        )

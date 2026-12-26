"""Automated OpenType, RFN, COLR/CPAL, and HarfBuzz shaping tests for Lectio Greek."""

from __future__ import annotations

import unicodedata
from pathlib import Path

import pytest
import uharfbuzz as hb
from fontTools.ttLib import TTFont

from biblical_fonts.build.greek_colr import (
    ABOVE_TEXT_CUES,
    GREEK_CUE_TEXT_LABELS,
    UNIFORM_ABOVE_BASELINE_Y,
    UNIFORM_BELOW_BASELINE_Y,
    UNIFORM_SMOOTH_DOT_Y,
    UNIFORM_SUBSCRIPT_BAR_TOP_Y,
)
from biblical_fonts.specs.loader import load_corpus, load_rules
from biblical_fonts.specs.schema import TestCase as CorpusCase

REPO_ROOT = Path(__file__).resolve().parent.parent
DIST_DIR = REPO_ROOT / "dist"
TTF_PATH = DIST_DIR / "LectioGreek-Regular.ttf"
WOFF2_PATH = DIST_DIR / "LectioGreek-Regular.woff2"
OFL_PATH = DIST_DIR / "OFL-Greek.txt"

GREEK_RULES = load_rules(REPO_ROOT / "specs" / "greek" / "rules.yaml")
GREEK_CORPUS = load_corpus(REPO_ROOT / "specs" / "greek" / "corpus.yaml", rules=GREEK_RULES)
ALL_GREEK_CASES: tuple[CorpusCase, ...] = (*GREEK_CORPUS.passages, *GREEK_CORPUS.edge_cases)
VALID_CUE_IDS = frozenset(GREEK_RULES.cues.keys())
ALL_CUE_IDS = VALID_CUE_IDS | frozenset(GREEK_CUE_TEXT_LABELS.keys())

JOHN_3_16 = (
    "Οὕτως γὰρ ἠγάπησεν ὁ θεὸς τὸν κόσμον, "
    "ὥστε τὸν υἱὸν τὸν μονογενῆ ἔδωκεν, "
    "ἵνα πᾶς ὁ πιστεύων εἰς αὐτὸν μὴ ἀπόληται ἀλλʼ ἔχῃ ζωὴν αἰώνιον."
)


@pytest.fixture(scope="module")
def hb_font() -> hb.Font:
    assert TTF_PATH.exists(), (
        f"Missing built font: {TTF_PATH}. Run `uv run python -m biblical_fonts.build.greek` first."
    )
    blob = hb.Blob.from_file_path(str(TTF_PATH))
    face = hb.Face(blob)
    return hb.Font(face)


def _shape(
    font: hb.Font,
    text: str,
    *,
    calt: bool = True,
    ccmp: bool = True,
) -> tuple[list[tuple[int, str]], int]:
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"calt": calt, "ccmp": ccmp})

    glyphs: list[tuple[int, str]] = []
    total_advance = 0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions, strict=True):
        glyph_name = font.glyph_to_string(info.codepoint)
        glyphs.append((info.cluster, glyph_name))
        total_advance += pos.x_advance
    return glyphs, total_advance


def _extract_cues(shaped: list[tuple[int, str]]) -> list[tuple[int, str]]:
    fired: list[tuple[int, str]] = []
    for cluster, glyph_name in shaped:
        parts = glyph_name.split(".")
        for suffix in parts[1:]:
            if suffix in VALID_CUE_IDS:
                fired.append((cluster, suffix))
    return fired


def _extract_all_cues(shaped: list[tuple[int, str]]) -> list[tuple[int, str]]:
    fired: list[tuple[int, str]] = []
    for cluster, glyph_name in shaped:
        parts = glyph_name.split(".")
        for suffix in parts[1:]:
            if suffix in ALL_CUE_IDS:
                fired.append((cluster, suffix))
    return fired


def _find_nth_occurrence(text: str, substring: str, occurrence: int) -> int:
    start = -1
    for _ in range(occurrence):
        start = text.find(substring, start + 1)
        if start == -1:
            raise AssertionError(
                f"Substring {substring!r} occurrence {occurrence} not found in {text!r}"
            )
    return start


@pytest.mark.parametrize("font_path", [TTF_PATH, WOFF2_PATH], ids=["ttf", "woff2"])
def test_rfn_and_name_metadata(font_path: Path) -> None:
    assert font_path.exists(), f"Missing built font artifact: {font_path}"
    with TTFont(font_path) as font:
        name_table = font["name"]
        assert len(name_table.names) > 0
        for record in name_table.names:
            text = record.toUnicode()
            lower = text.lower()
            assert "gentium" not in lower, (
                f"Upstream RFN 'gentium' leaked in {font_path.name} "
                f"nameID={record.nameID}: {text!r}"
            )
            assert "sil" not in lower, (
                f"Upstream RFN 'sil' leaked in {font_path.name} "
                f"nameID={record.nameID}: {text!r}"
            )

        assert name_table.getDebugName(1) == "Lectio Greek"
        assert name_table.getDebugName(2) == "Regular"
        assert name_table.getDebugName(4) == "Lectio Greek Regular"
        assert name_table.getDebugName(6) == "LectioGreek-Regular"
        assert font["OS/2"].achVendID == "LECT"
        assert font["OS/2"].version >= 4
        assert (font["OS/2"].fsSelection & 0x80) != 0
        assert round(font["head"].fontRevision, 3) == 0.100
        assert "DSIG" not in font
        assert "Silt" not in font


def test_colr_v0_and_cpal_v1_palettes() -> None:
    with TTFont(TTF_PATH) as font:
        assert "COLR" in font
        assert "CPAL" in font
        assert font["COLR"].version == 0
        cpal = font["CPAL"]
        assert cpal.version == 1
        assert len(cpal.palettes) == 3
        assert cpal.paletteTypes == [0x0002, 0x0001, 0x0003]

        expected_palettes = [
            [(0xF5, 0xA5, 0x24, 0xFF), (0x64, 0x74, 0x8B, 0xFF)],
            [(0xC8, 0x75, 0x0B, 0xFF), (0x64, 0x74, 0x8B, 0xFF)],
            [(0x00, 0x00, 0x00, 0x00), (0x00, 0x00, 0x00, 0x00)],
        ]
        for idx, expected in enumerate(expected_palettes):
            actual = [(c.red, c.green, c.blue, c.alpha) for c in cpal.palettes[idx]]
            assert actual == expected, f"Palette {idx} mismatch: {actual} != {expected}"

        # Verify foreground inheritance (0xFFFF) on every COLR glyph's base layer
        for glyph_name, layers in font["COLR"].ColorLayers.items():
            assert layers[0].colorID == 0xFFFF, (
                f"COLR glyph {glyph_name} layer 0 must inherit foreground (0xFFFF)"
            )


def test_ofl_license_bundled() -> None:
    assert OFL_PATH.exists()
    content = OFL_PATH.read_text(encoding="utf-8")
    assert "SIL OPEN FONT LICENSE Version 1.1" in content
    assert "Copyright (c) 2003-2025 SIL Global" in content
    assert "Lectio Fonts Contributors" in content


def test_vertical_metrics_and_cue_clearance() -> None:
    with TTFont(TTF_PATH) as font:
        glyf = font["glyf"]
        os2 = font["OS/2"]
        hhea = font["hhea"]

        for target, layers in font["COLR"].ColorLayers.items():
            base_name = layers[0].name
            base = glyf[base_name]
            base.recalcBounds(glyf)
            cue_layers = [layer.name for layer in layers[1:] if layer.name != base_name]
            for cue_name in cue_layers:
                cg = glyf[cue_name]
                cg.recalcBounds(glyf)
                assert cg.yMax <= os2.sTypoAscender, f"{cue_name} clips sTypoAscender"
                assert cg.yMax <= os2.usWinAscent, f"{cue_name} clips usWinAscent"
                assert cg.yMax <= hhea.ascender, f"{cue_name} clips hhea.ascender"
                assert cg.yMin >= os2.sTypoDescender, f"{cue_name} clips sTypoDescender"
                assert cg.yMin >= -os2.usWinDescent, f"{cue_name} clips usWinDescent"
                assert cg.yMin >= hhea.descender, f"{cue_name} clips hhea.descender"
                assert cg.yMin >= base.yMax or cg.yMax <= base.yMin, (
                    f"{target}: cue {cue_name} overlaps base {base_name}"
                )
            for i in range(len(cue_layers)):
                for j in range(i + 1, len(cue_layers)):
                    g1, g2 = glyf[cue_layers[i]], glyf[cue_layers[j]]
                    assert g1.yMin >= g2.yMax or g1.yMax <= g2.yMin, (
                        f"{target}: cues {cue_layers[i]} and {cue_layers[j]} overlap"
                    )


@pytest.mark.parametrize("case", ALL_GREEK_CASES, ids=lambda c: c.id)
def test_zero_advance_width_shift(hb_font: hb.Font, case: CorpusCase) -> None:
    _, adv_on = _shape(hb_font, case.text, calt=True, ccmp=True)
    _, adv_off = _shape(hb_font, case.text, calt=False, ccmp=True)
    assert adv_on == adv_off, (
        f"{case.id}: advance width shifted when calt toggled ({adv_on} != {adv_off})"
    )


@pytest.mark.parametrize("case", ALL_GREEK_CASES, ids=lambda c: c.id)
def test_harfbuzz_shaping_parity(hb_font: hb.Font, case: CorpusCase) -> None:
    nfc_text = unicodedata.normalize("NFC", case.text)
    shaped_nfc, _ = _shape(hb_font, nfc_text, calt=True, ccmp=True)
    fired_nfc = _extract_cues(shaped_nfc)
    fired_set = set(fired_nfc)

    expected_set: set[tuple[int, str]] = set()
    for exp in case.expected_cues:
        pos = _find_nth_occurrence(nfc_text, exp.substring, exp.occurrence)
        expected_set.add((pos, exp.cue_id))
        assert (pos, exp.cue_id) in fired_set, (
            f"{case.id}: expected cue {exp.cue_id!r} on {exp.substring!r} "
            f"(occurrence {exp.occurrence} at index {pos}), got {fired_nfc}"
        )

    for forb in case.forbidden_cues:
        pos = _find_nth_occurrence(nfc_text, forb.substring, forb.occurrence)
        assert (pos, forb.cue_id) not in fired_set, (
            f"{case.id}: forbidden cue {forb.cue_id!r} fired on {forb.substring!r} "
            f"(occurrence {forb.occurrence} at index {pos})"
        )

    if case.exhaustive:
        extra = fired_set - expected_set
        assert not extra, f"{case.id}: unexpected extra cues fired: {sorted(extra)}"

    if case.normalization_check:
        nfd_text = unicodedata.normalize("NFD", case.text)
        shaped_nfd, _ = _shape(hb_font, nfd_text, calt=True, ccmp=True)
        cues_nfc = [cue_id for _, cue_id in fired_nfc]
        cues_nfd = [cue_id for _, cue_id in _extract_cues(shaped_nfd)]
        assert cues_nfd == cues_nfc, (
            f"{case.id}: NFC/NFD parity mismatch:\n  NFC: {cues_nfc}\n  NFD: {cues_nfd}"
        )


def test_complete_alphabet_and_polytonic_coverage(hb_font: hb.Font) -> None:
    """Every Greek character in WORD_CHAR gets a phonetic cue with NFC/NFD parity."""
    word_chars = sorted(GREEK_RULES.expanded_classes["WORD_CHAR"])
    for ch in word_chars:
        shaped_nfc, adv_on = _shape(hb_font, ch, calt=True, ccmp=True)
        _, adv_off = _shape(hb_font, ch, calt=False, ccmp=True)
        assert adv_on == adv_off, f"Advance shift on {ch!r}"

        cues_nfc = [cue_id for _, cue_id in _extract_all_cues(shaped_nfc)]
        assert len(cues_nfc) >= 1, f"Character {ch!r} (U+{ord(ch):04X}) received no phonetic cue"

        # Every character must have at least one audible text cue, with at most one per lane
        text_cues = [c for c in cues_nfc if c in GREEK_CUE_TEXT_LABELS]
        above_text = [c for c in text_cues if c in ABOVE_TEXT_CUES]
        below_text = [c for c in text_cues if c not in ABOVE_TEXT_CUES]
        assert len(text_cues) >= 1, f"Character {ch!r} has no text cue: {cues_nfc}"
        assert len(above_text) <= 1, f"Character {ch!r} has multiple above cues: {above_text}"
        assert len(below_text) <= 1, f"Character {ch!r} has multiple below cues: {below_text}"
        if ch in ("ῥ", "Ῥ"):
            assert above_text == ["rough_rho"] and below_text == []
        else:
            assert len(below_text) == 1, f"Character {ch!r} missing below text cue: {cues_nfc}"

        # NFC/NFD parity for all cues including base_* defaults
        nfd = unicodedata.normalize("NFD", ch)
        shaped_nfd, _ = _shape(hb_font, nfd, calt=True, ccmp=True)
        cues_nfd = [cue_id for _, cue_id in _extract_all_cues(shaped_nfd)]
        assert cues_nfd == cues_nfc, f"NFC/NFD mismatch on {ch!r}: {cues_nfc} != {cues_nfd}"


@pytest.mark.parametrize(
    ("text", "expected_cues"),
    [
        # Diphthongs suppress default cue on 2nd vowel while preserving breathing on 2nd vowel
        ("αι", [(0, "diphthong_ai")]),
        ("ει", [(0, "diphthong_ei")]),
        ("οι", [(0, "diphthong_oi")]),
        ("υι", [(0, "diphthong_ui")]),
        ("αυ", [(0, "diphthong_au")]),
        ("ευ", [(0, "diphthong_eu")]),
        ("ηυ", [(0, "diphthong_hu")]),
        ("ου", [(0, "diphthong_ou")]),
        ("οὗ", [(0, "diphthong_ou"), (1, "rough_breathing")]),
        ("υἱ", [(0, "diphthong_ui"), (1, "rough_breathing")]),
        ("αὐ", [(0, "diphthong_au"), (1, "smooth_breathing")]),
        # Diaeresis blocks diphthong so both vowels get default cues
        ("αΐ", [(0, "base_alpha"), (1, "base_iota")]),
        # Gamma-nasals suppress default cue on 2nd consonant
        ("γγ", [(0, "gamma_nasal_gg")]),
        ("γκ", [(0, "gamma_nasal_gk")]),
        ("γξ", [(0, "gamma_nasal_gx")]),
        ("γχ", [(0, "gamma_nasal_gch")]),
        # Rough rho suppresses base_rho; smooth rho stacks with base_rho
        ("ῥ", [(0, "rough_rho")]),
        ("Ῥ", [(0, "rough_rho")]),
        ("ῤ", [(0, "smooth_breathing"), (0, "base_rho")]),
        # Triple-stacked alpha with breathing + subscript + base_alpha
        ("ᾄ", [(0, "smooth_breathing"), (0, "iota_subscript_silent"), (0, "base_alpha")]),
        # Final sigma and uppercase letters
        ("ς", [(0, "base_sigma")]),
        ("Σ", [(0, "base_sigma")]),
    ],
)
def test_zero_double_cueing_contextual_precedence(
    hb_font: hb.Font,
    text: str,
    expected_cues: list[tuple[int, str]],
) -> None:
    shaped, _ = _shape(hb_font, text, calt=True, ccmp=True)
    actual = _extract_all_cues(shaped)
    assert actual == expected_cues, f"{text!r}: expected {expected_cues}, got {actual}"


def test_uniform_vertical_baselines_and_metrics() -> None:
    with TTFont(TTF_PATH) as font:
        glyf = font["glyf"]
        os2 = font["OS/2"]
        hhea = font["hhea"]

        assert os2.sTypoAscender == 2650
        assert os2.usWinAscent == 2650
        assert hhea.ascender == 2650
        assert os2.sTypoDescender == -1600
        assert os2.usWinDescent == 1600
        assert hhea.descender == -1600

        # Every cue layer across the entire font must use non-foreground palette index (0 or 1)
        for target, layers in font["COLR"].ColorLayers.items():
            assert layers[0].colorID == 0xFFFF, f"{target} base layer must inherit foreground"
            for layer in layers[1:]:
                assert layer.colorID in (0, 1), (
                    f"{target} cue layer {layer.name} has invalid colorID {layer.colorID}"
                )

        # Verify identical vertical bounds for same cue_id across all base glyphs
        cue_y_bounds: dict[str, set[tuple[int, int]]] = {}
        for gname in font.getGlyphOrder():
            if not gname.startswith("cue."):
                continue
            cue_id = gname.rsplit(".", 1)[1]
            g = glyf[gname]
            g.recalcBounds(glyf)
            cue_y_bounds.setdefault(cue_id, set()).add((g.yMin, g.yMax))

            if cue_id == "smooth_breathing":
                assert g.yMin == UNIFORM_SMOOTH_DOT_Y
            elif cue_id == "iota_subscript_silent":
                assert g.yMax == UNIFORM_SUBSCRIPT_BAR_TOP_Y
            elif cue_id in (
                "rough_breathing",
                "rough_rho",
                "gamma_nasal_gg",
                "gamma_nasal_gk",
                "gamma_nasal_gx",
                "gamma_nasal_gch",
            ):
                assert g.yMin >= UNIFORM_ABOVE_BASELINE_Y - 180
                assert g.yMax <= os2.sTypoAscender
            else:
                assert g.yMin >= UNIFORM_BELOW_BASELINE_Y - 180
                assert g.yMax <= UNIFORM_SUBSCRIPT_BAR_TOP_Y - 54

        for cue_id, bounds in cue_y_bounds.items():
            assert len(bounds) == 1, (
                f"Cue {cue_id} has non-uniform vertical bounds across glyphs: {sorted(bounds)}"
            )


def test_zero_horizontal_collisions_on_john_3_16(hb_font: hb.Font) -> None:
    """Adjacent cues in the same lane must not collide horizontally in John 3:16."""
    _, adv_on = _shape(hb_font, JOHN_3_16, calt=True, ccmp=True)
    _, adv_off = _shape(hb_font, JOHN_3_16, calt=False, ccmp=True)
    assert adv_on == adv_off

    buf = hb.Buffer()
    buf.add_str(JOHN_3_16)
    buf.guess_segment_properties()
    hb.shape(hb_font, buf, {"calt": True, "ccmp": True})

    with TTFont(TTF_PATH) as font:
        glyf = font["glyf"]
        colr = font["COLR"].ColorLayers

        above_boxes: list[tuple[int, int, str]] = []
        below_boxes: list[tuple[int, int, str]] = []
        pen_x = 0
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions, strict=True):
            gname = hb_font.glyph_to_string(info.codepoint)
            if gname in colr:
                for layer in colr[gname][1:]:
                    lg = glyf[layer.name]
                    lg.recalcBounds(glyf)
                    x0 = pen_x + pos.x_offset + lg.xMin
                    x1 = pen_x + pos.x_offset + lg.xMax
                    if lg.yMin > 0:
                        above_boxes.append((x0, x1, layer.name))
                    elif lg.yMax < UNIFORM_SUBSCRIPT_BAR_TOP_Y - 54:
                        below_boxes.append((x0, x1, layer.name))
            pen_x += pos.x_advance

        assert len(below_boxes) > 50
        for lane_name, boxes in (("above", above_boxes), ("below", below_boxes)):
            for (prev_x0, prev_x1, prev_name), (cur_x0, cur_x1, cur_name) in zip(
                boxes, boxes[1:], strict=False
            ):
                assert cur_x0 > prev_x1, (
                    f"Horizontal collision in {lane_name} lane: "
                    f"{prev_name} [{prev_x0}, {prev_x1}] overlaps "
                    f"{cur_name} [{cur_x0}, {cur_x1}]"
                )

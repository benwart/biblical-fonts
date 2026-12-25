"""Automated OpenType, RFN, COLR/CPAL, GPOS, and HarfBuzz RTL tests for Lectio Hebrew."""

from __future__ import annotations

import unicodedata
from pathlib import Path

import pytest
import uharfbuzz as hb
from fontTools.ttLib import TTFont

from biblical_fonts.specs.loader import load_corpus, load_rules
from biblical_fonts.specs.schema import TestCase as CorpusCase

REPO_ROOT = Path(__file__).resolve().parent.parent
DIST_DIR = REPO_ROOT / "dist"
TTF_PATH = DIST_DIR / "LectioHebrew-Regular.ttf"
WOFF2_PATH = DIST_DIR / "LectioHebrew-Regular.woff2"
OFL_PATH = DIST_DIR / "OFL-Hebrew.txt"

HEBREW_RULES = load_rules(REPO_ROOT / "specs" / "hebrew" / "rules.yaml")
HEBREW_CORPUS = load_corpus(REPO_ROOT / "specs" / "hebrew" / "corpus.yaml", rules=HEBREW_RULES)
ALL_HEBREW_CASES: tuple[CorpusCase, ...] = (*HEBREW_CORPUS.passages, *HEBREW_CORPUS.edge_cases)
VALID_CUE_IDS = frozenset(HEBREW_RULES.cues.keys())


@pytest.fixture(scope="module")
def hb_font() -> hb.Font:
    assert TTF_PATH.exists(), (
        f"Missing built font: {TTF_PATH}. Run `uv run python -m biblical_fonts.build.hebrew` first."
    )
    blob = hb.Blob.from_file_path(str(TTF_PATH))
    face = hb.Face(blob)
    return hb.Font(face)


def _shape_rtl(
    font: hb.Font,
    text: str,
    *,
    calt: bool = True,
    ccmp: bool = True,
) -> tuple[list[tuple[int, str, int, int, int]], int]:
    """Shape text in HarfBuzz RTL Hebrew mode.

    Returns ([(cluster, glyph_name, x_advance, x_offset, y_offset), ...], total_advance).
    """
    buf = hb.Buffer()
    buf.add_str(text)
    buf.direction = "rtl"
    buf.script = "hebr"
    buf.language = "he"
    hb.shape(font, buf, {"calt": calt, "ccmp": ccmp})

    glyphs: list[tuple[int, str, int, int, int]] = []
    total_advance = 0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions, strict=True):
        glyph_name = font.glyph_to_string(info.codepoint)
        glyphs.append((info.cluster, glyph_name, pos.x_advance, pos.x_offset, pos.y_offset))
        total_advance += pos.x_advance
    return glyphs, total_advance


def _extract_cues_logical(
    shaped: list[tuple[int, str, int, int, int]],
) -> list[tuple[int, str]]:
    """Extract (cluster, cue_id) pairs sorted in logical cluster order."""
    fired: list[tuple[int, str]] = []
    for cluster, glyph_name, _, _, _ in shaped:
        parts = glyph_name.split(".")
        for suffix in parts[1:]:
            if suffix in VALID_CUE_IDS:
                fired.append((cluster, suffix))
    fired.sort(key=lambda item: (item[0], item[1]))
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


def _owning_base_cluster(text: str, char_index: int) -> int:
    """Return the string index of the base character owning `char_index` in HarfBuzz clustering."""
    idx = char_index
    while idx > 0 and unicodedata.combining(text[idx]) > 0:
        idx -= 1
    return idx


@pytest.mark.parametrize("font_path", [TTF_PATH, WOFF2_PATH], ids=["ttf", "woff2"])
def test_rfn_and_name_metadata(font_path: Path) -> None:
    assert font_path.exists(), f"Missing built font artifact: {font_path}"
    with TTFont(font_path) as font:
        name_table = font["name"]
        assert len(name_table.names) > 0
        for record in name_table.names:
            text = record.toUnicode()
            lowered = text.lower()
            assert "noto" not in lowered, (
                f"Upstream 'noto' leaked in {font_path.name} nameID={record.nameID}: {text!r}"
            )
            assert "monotype" not in lowered, (
                f"Upstream 'monotype' leaked in {font_path.name} nameID={record.nameID}: {text!r}"
            )
            assert "source" not in lowered, (
                f"Upstream 'source' leaked in {font_path.name} nameID={record.nameID}: {text!r}"
            )

        assert name_table.getDebugName(1) == "Lectio Hebrew"
        assert name_table.getDebugName(2) == "Regular"
        assert name_table.getDebugName(4) == "Lectio Hebrew Regular"
        assert name_table.getDebugName(6) == "LectioHebrew-Regular"
        assert font["OS/2"].achVendID == "LECT"
        assert font["OS/2"].version >= 4
        assert (font["OS/2"].fsSelection & 0x80) != 0
        assert font["OS/2"].sTypoDescender <= -350
        assert font["OS/2"].usWinDescent >= 350
        assert font["OS/2"].sTypoLineGap == 0
        assert font["hhea"].lineGap == 0
        assert round(font["head"].fontRevision, 3) == 0.100
        assert "DSIG" not in font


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
            [
                (0xF5, 0xA5, 0x24, 0xFF),
                (0x64, 0x74, 0x8B, 0xFF),
                (0x38, 0xBD, 0xF8, 0xFF),
            ],
            [
                (0xC8, 0x75, 0x0B, 0xFF),
                (0x64, 0x74, 0x8B, 0xFF),
                (0x02, 0x84, 0xC7, 0xFF),
            ],
            [
                (0x00, 0x00, 0x00, 0x00),
                (0x00, 0x00, 0x00, 0x00),
                (0x00, 0x00, 0x00, 0x00),
            ],
        ]
        for idx, expected in enumerate(expected_palettes):
            actual = [(c.red, c.green, c.blue, c.alpha) for c in cpal.palettes[idx]]
            assert actual == expected, f"Palette {idx} mismatch: {actual} != {expected}"

        colr_layers = font["COLR"].ColorLayers
        for glyph_name, layers in colr_layers.items():
            assert layers[0].colorID == 0xFFFF, (
                f"COLR glyph {glyph_name} layer 0 must inherit foreground (0xFFFF)"
            )

        # Furtive patah includes geometric arrow layer below patah
        assert "uni05B7.furtive_patah" in colr_layers
        fp_layers = colr_layers["uni05B7.furtive_patah"]
        assert len(fp_layers) == 3
        assert fp_layers[2].name == "cue.uni05B7.furtive_patah"
        arrow_glyph = font["glyf"]["cue.uni05B7.furtive_patah"]
        arrow_glyph.recalcBounds(font["glyf"])
        assert arrow_glyph.numberOfContours > 0
        assert arrow_glyph.yMax < -137  # strictly below patah yMin

        # Suppressed pass-through clones exist in glyf/GDEF but have NO COLR entry
        gdef_classes = font["GDEF"].table.GlyphClassDef.classDefs
        for suppressed in ("uni05B8.suppressed", "uni05B0.suppressed"):
            assert suppressed in font["glyf"]
            assert suppressed not in colr_layers
            assert gdef_classes.get(suppressed) == 3


def test_ofl_license_bundled() -> None:
    assert OFL_PATH.exists()
    content = OFL_PATH.read_text(encoding="utf-8")
    assert "SIL OPEN FONT LICENSE Version 1.1" in content
    assert "Copyright 2022 The Noto Project Authors" in content
    assert (
        "Copyright 2014 - 2023 Adobe (http://www.adobe.com/), "
        "with Reserved Font Name 'Source'. All Rights Reserved."
    ) in content
    assert "Lectio Fonts Contributors" in content


def test_spoken_hebrew_latin_cue_layers_and_vertical_metrics() -> None:
    expected_spoken_cues = [
        ("uni05D1", "begadkefat_hard_b"),
        ("uni05D1", "begadkefat_soft_v"),
        ("uni05DB", "begadkefat_hard_k"),
        ("uni05DB", "begadkefat_soft_kh"),
        ("uni05E4", "begadkefat_hard_p"),
        ("uni05E4", "begadkefat_soft_f"),
        ("uni05C1", "shin_sh"),
        ("uni05C2", "sin_s"),
        ("uni05BC", "dagesh_chazak"),
        ("uni05B0", "sheva_vocal"),
        ("uni05B8", "qamats_gadol"),
        ("uni05B8", "qamats_qatan"),
        ("uni05C7", "qamats_qatan"),
        ("uni05B7", "furtive_patah"),
    ]
    assert len({cue_id for _, cue_id in expected_spoken_cues}) == 13

    silent_cues = [
        ("uni05B0", "sheva_silent"),
        ("uni05D0", "quiescent_alef"),
        ("uni05D4", "silent_final_he"),
    ]

    with TTFont(TTF_PATH) as font:
        glyf = font["glyf"]
        colr_layers = font["COLR"].ColorLayers
        os2 = font["OS/2"]
        hhea = font["hhea"]

        for base_glyph, cue_id in expected_spoken_cues:
            target = f"{base_glyph}.{cue_id}"
            cue_glyph_name = f"cue.{base_glyph}.{cue_id}"
            assert target in colr_layers, f"Missing COLR entry for {target}"
            layers = colr_layers[target]
            assert len(layers) == 3, f"Expected 3 COLR layers for {target}, got {len(layers)}"
            assert layers[0].name == base_glyph and layers[0].colorID == 0xFFFF
            assert layers[1].name == base_glyph
            assert layers[2].name == cue_glyph_name
            assert layers[2].colorID == layers[1].colorID

            assert cue_glyph_name in glyf, f"Missing cue glyph {cue_glyph_name}"
            cue_glyph = glyf[cue_glyph_name]
            cue_glyph.recalcBounds(glyf)
            assert cue_glyph.numberOfContours > 0, f"Empty cue outline for {cue_glyph_name}"
            assert cue_glyph.yMax <= os2.sTypoAscender
            assert cue_glyph.yMax <= os2.usWinAscent
            assert cue_glyph.yMax <= hhea.ascender
            assert cue_glyph.yMin >= os2.sTypoDescender
            assert cue_glyph.yMin >= -os2.usWinDescent
            assert cue_glyph.yMin >= hhea.descender

        for base_glyph, cue_id in silent_cues:
            target = f"{base_glyph}.{cue_id}"
            assert target in colr_layers
            assert len(colr_layers[target]) == 2
            assert f"cue.{base_glyph}.{cue_id}" not in glyf

        # Verify lane separation at scaled cue size:
        # 1. Above-lane cues stay strictly above consonants and shin/sin dots
        above_lane_cues = [
            "cue.uni05D1.begadkefat_hard_b",
            "cue.uni05D1.begadkefat_soft_v",
            "cue.uni05DB.begadkefat_hard_k",
            "cue.uni05DB.begadkefat_soft_kh",
            "cue.uni05E4.begadkefat_hard_p",
            "cue.uni05E4.begadkefat_soft_f",
            "cue.uni05C1.shin_sh",
            "cue.uni05C2.sin_s",
        ]
        top_mark_ymax = max(glyf[g].yMax for g in ("uni05C1", "uni05C2"))
        above_lane_ymin = min(glyf[g].yMin for g in above_lane_cues)
        above_lane_ymax = max(glyf[g].yMax for g in above_lane_cues)
        assert above_lane_ymin > top_mark_ymax, (
            f"Above-lane cue yMin ({above_lane_ymin}) must clear top marks ({top_mark_ymax})"
        )

        # 2. Upper-staggered dagesh_chazak clears above-lane begadkefat by >= 60 UPM
        chazak = glyf["cue.uni05BC.dagesh_chazak"]
        assert chazak.yMin >= above_lane_ymax + 60, (
            f"dagesh_chazak yMin ({chazak.yMin}) must clear above-lane yMax ({above_lane_ymax}) "
            "by >= 60 UPM"
        )

        # 3. Below-lane text cues stay strictly below niqqud and furtive_patah arrow (yMin=-210)
        niqqud_ymin = min(glyf[g].yMin for g in ("uni05B0", "uni05B8", "uni05C7", "uni05B7"))
        furtive_arrow_ymin = -210
        below_lane_cues = [
            "cue.uni05B0.sheva_vocal",
            "cue.uni05B8.qamats_gadol",
            "cue.uni05B8.qamats_qatan",
            "cue.uni05C7.qamats_qatan",
        ]
        for cue_name in below_lane_cues:
            cue_ymax = glyf[cue_name].yMax
            assert cue_ymax < niqqud_ymin, (
                f"{cue_name} yMax ({cue_ymax}) overlaps niqqud yMin ({niqqud_ymin})"
            )
            assert cue_ymax < furtive_arrow_ymin, (
                f"{cue_name} yMax ({cue_ymax}) overlaps furtive_patah arrow ({furtive_arrow_ymin})"
            )


def test_gpos_mark_base_attachment_preserved(hb_font: hb.Font) -> None:
    """Verify niqqud & te'amim keep exact MarkBasePos offsets and do not collapse to (0, 0)."""
    samples = [
        "בְּרֵאשִׁ֖ית",
        "חָכְמָ֥ה",
        "רוּחַ",
        "זָכְרָה",
        "יְדַבְּרוּ",
        "בָּֽזוּ",
    ]
    non_zero_mark_offsets = 0
    for text in samples:
        shaped_on, _ = _shape_rtl(hb_font, text, calt=True, ccmp=True)
        shaped_off, _ = _shape_rtl(hb_font, text, calt=False, ccmp=True)
        assert len(shaped_on) == len(shaped_off), f"Glyph count changed for {text!r}"

        for on_g, off_g in zip(shaped_on, shaped_off, strict=True):
            assert on_g[0] == off_g[0], f"Cluster mismatch for {text!r}: {on_g} vs {off_g}"
            assert on_g[2] == off_g[2], f"Advance mismatch for {text!r}: {on_g} vs {off_g}"
            assert (on_g[3], on_g[4]) == (off_g[3], off_g[4]), (
                f"GPOS MarkBasePos offset collapsed/drifted for {text!r}: "
                f"{on_g[1]} ({on_g[3]}, {on_g[4]}) != {off_g[1]} ({off_g[3]}, {off_g[4]})"
            )
            if on_g[2] == 0 and (on_g[3] != 0 or on_g[4] != 0):
                non_zero_mark_offsets += 1

    assert non_zero_mark_offsets > 0, "Expected non-zero GPOS MarkBasePos mark offsets"


@pytest.mark.parametrize("case", ALL_HEBREW_CASES, ids=lambda c: c.id)
def test_zero_advance_width_shift(hb_font: hb.Font, case: CorpusCase) -> None:
    _, adv_on = _shape_rtl(hb_font, case.text, calt=True, ccmp=True)
    _, adv_off = _shape_rtl(hb_font, case.text, calt=False, ccmp=True)
    assert adv_on == adv_off, (
        f"{case.id}: advance width shifted when calt toggled ({adv_on} != {adv_off})"
    )


@pytest.mark.parametrize("case", ALL_HEBREW_CASES, ids=lambda c: c.id)
def test_harfbuzz_rtl_shaping_parity(hb_font: hb.Font, case: CorpusCase) -> None:
    text = case.text
    shaped, _ = _shape_rtl(hb_font, text, calt=True, ccmp=True)
    fired = _extract_cues_logical(shaped)
    fired_set = set(fired)

    expected_set: set[tuple[int, str]] = set()
    for exp in case.expected_cues:
        char_pos = _find_nth_occurrence(text, exp.substring, exp.occurrence)
        cluster = _owning_base_cluster(text, char_pos)
        expected_set.add((cluster, exp.cue_id))
        assert (cluster, exp.cue_id) in fired_set, (
            f"{case.id}: expected cue {exp.cue_id!r} on {exp.substring!r} "
            f"(occurrence {exp.occurrence} at char {char_pos}, cluster {cluster}), got {fired}"
        )

    for forb in case.forbidden_cues:
        char_pos = _find_nth_occurrence(text, forb.substring, forb.occurrence)
        cluster = _owning_base_cluster(text, char_pos)
        assert (cluster, forb.cue_id) not in fired_set, (
            f"{case.id}: forbidden cue {forb.cue_id!r} fired on {forb.substring!r} "
            f"(occurrence {forb.occurrence} at char {char_pos}, cluster {cluster})"
        )

    if case.exhaustive:
        extra = fired_set - expected_set
        assert not extra, f"{case.id}: unexpected extra cues fired: {sorted(extra)}"

    if case.normalization_check:
        nfc_text = unicodedata.normalize("NFC", text)
        nfd_text = unicodedata.normalize("NFD", text)
        cues_nfc = [cue_id for _, cue_id in _extract_cues_logical(_shape_rtl(hb_font, nfc_text)[0])]
        cues_nfd = [cue_id for _, cue_id in _extract_cues_logical(_shape_rtl(hb_font, nfd_text)[0])]
        assert cues_nfd == cues_nfc, (
            f"{case.id}: NFC/NFD parity mismatch:\n  NFC: {cues_nfc}\n  NFD: {cues_nfd}"
        )


@pytest.mark.parametrize(
    ("decomposed", "presentation_form"),
    [
        ("בְּרֵאשִׁית", "בְּרֵאשִׁית"),
        ("יִשְׂרָאֵל", "יִשְׂרָאֵל"),
        ("כָּל־", "כָּל־"),
        ("פָּעֳלוֹ", "פָּעֳלוֹ"),
        ("וּבְכָל־", "וּבְכָל־"),
        ("גָּבֹהַּ", "גָּבֹהַּ"),
    ],
)
def test_hebrew_presentation_form_parity(
    hb_font: hb.Font,
    decomposed: str,
    presentation_form: str,
) -> None:
    cues_dec = [cue_id for _, cue_id in _extract_cues_logical(_shape_rtl(hb_font, decomposed)[0])]
    cues_pres = [
        cue_id for _, cue_id in _extract_cues_logical(_shape_rtl(hb_font, presentation_form)[0])
    ]
    assert cues_pres == cues_dec, (
        f"Presentation form parity mismatch for {decomposed!r} vs {presentation_form!r}: "
        f"{cues_pres} != {cues_dec}"
    )


def test_neutral_minimal_pair_exceptions_suppressed(hb_font: hb.Font) -> None:
    """All three neutral minimal pairs suppress qamats and sheva guessing."""
    for word in ("זָכְרָה", "שָׁמְרָה", "אָכְלָה"):
        shaped, _ = _shape_rtl(hb_font, word, calt=True, ccmp=True)
        glyph_names = {g[1] for g in shaped}
        cues = {cue_id for _, cue_id in _extract_cues_logical(shaped)}
        assert "uni05B8.suppressed" in glyph_names, f"Expected uni05B8.suppressed in {word!r}"
        assert "uni05B0.suppressed" in glyph_names, f"Expected uni05B0.suppressed in {word!r}"
        assert not (cues & {"qamats_qatan", "qamats_gadol", "sheva_vocal", "sheva_silent"}), (
            f"Unexpected qamats/sheva cue in neutral pair {word!r}: {cues}"
        )

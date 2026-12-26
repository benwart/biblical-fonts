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
        ("uni05DA", "begadkefat_hard_k"),
        ("uni05DB", "begadkefat_hard_k"),
        ("uni05DB", "begadkefat_soft_kh"),
        ("uni05E4", "begadkefat_hard_p"),
        ("uni05E4", "begadkefat_soft_f"),
        ("uni05C1", "shin_sh"),
        ("uni05C2", "sin_s"),
        ("uni05BC", "dagesh_chazak"),
        ("uni05BC", "base_shuruq"),
        ("uni05B0", "sheva_vocal"),
        ("uni05B8", "qamats_gadol"),
        ("uni05B8", "qamats_qatan"),
        ("uni05B8", "base_qamats"),
        ("uni05C7", "qamats_qatan"),
        ("uni05B7", "furtive_patah"),
        ("uni05B7", "base_patah"),
        ("uni05B1", "base_hataf_segol"),
        ("uni05B2", "base_hataf_patah"),
        ("uni05B3", "base_hataf_qamats"),
        ("uni05B4", "base_hiriq"),
        ("uni05B4.alt", "base_hiriq"),
        ("uni05B5", "base_tsere"),
        ("uni05B6", "base_segol"),
        ("uni05B9", "base_holam"),
        ("uni05BA", "base_holam"),
        ("uni05BB", "base_qubuts"),
        ("uni05D0", "base_alef"),
        ("uni05D2", "base_gimel"),
        ("uni05D3", "base_dalet"),
        ("uni05D4", "base_he"),
        ("uni05D5", "base_vav"),
        ("uni05D6", "base_zayin"),
        ("uni05D7", "base_het"),
        ("uni05D8", "base_tet"),
        ("uni05D9", "base_yod"),
        ("uni05DA", "base_final_kaf"),
        ("uni05DC", "base_lamed"),
        ("uni05DD", "base_final_mem"),
        ("uni05DE", "base_mem"),
        ("uni05DF", "base_final_nun"),
        ("uni05E0", "base_nun"),
        ("uni05E1", "base_samekh"),
        ("uni05E2", "base_ayin"),
        ("uni05E3", "base_final_pe"),
        ("uni05E5", "base_final_tsadi"),
        ("uni05E6", "base_tsadi"),
        ("uni05E7", "base_qof"),
        ("uni05E8", "base_resh"),
        ("uni05E9", "base_shin"),
        ("uni05EA", "base_tav"),
    ]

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

        assert os2.sTypoAscender == 1650
        assert hhea.ascender == 1650
        assert os2.usWinAscent == 1650
        assert os2.sTypoDescender == -800
        assert hhea.descender == -800
        assert os2.usWinDescent == 800

        for base_glyph, cue_id in expected_spoken_cues:
            target = f"{base_glyph}.{cue_id}"
            cue_glyph_name = f"cue.{target}"
            assert target in colr_layers, f"Missing COLR entry for {target}"
            layers = colr_layers[target]
            assert len(layers) == 3, f"Expected 3 COLR layers for {target}, got {len(layers)}"
            assert layers[0].name == base_glyph and layers[0].colorID == 0xFFFF
            assert layers[1].name == base_glyph and layers[1].colorID != 0xFFFF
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
            assert f"cue.{target}" not in glyf

        # Verify lane separation at scaled cue size:
        # 1. Above-lane cues stay strictly above consonants, te'amim, and shin/sin dots
        above_lane_cues = [
            f"cue.{base}.{cue}"
            for base, cue in expected_spoken_cues
            if cue.startswith(("begadkefat_", "shin_", "sin_"))
            or (cue.startswith("base_") and not base.startswith(("uni05B", "uni05C")))
        ]
        top_mark_ymax = max(glyf[g].yMax for g in ("uni05C1", "uni05C2", "uni05DC"))
        above_lane_ymin = min(glyf[g].yMin for g in above_lane_cues)
        above_lane_ymax = max(glyf[g].yMax for g in above_lane_cues)
        assert above_lane_ymin > top_mark_ymax, (
            f"Above-lane cue yMin ({above_lane_ymin}) must clear top marks ({top_mark_ymax})"
        )

        # 2. Upper-staggered dagesh_chazak clears above-lane cues by >= 60 UPM
        chazak = glyf["cue.uni05BC.dagesh_chazak"]
        assert chazak.yMin >= above_lane_ymax + 60, (
            f"dagesh_chazak yMin ({chazak.yMin}) must clear above-lane yMax ({above_lane_ymax}) "
            "by >= 60 UPM"
        )

        # 3. Below-lane text cues stay strictly below niqqud and furtive_patah arrow (yMin=-210)
        niqqud_ymin = min(glyf[g].yMin for g in ("uni05B0", "uni05B8", "uni05C7", "uni05B7"))
        furtive_arrow_ymin = -210
        below_lane_cues = [
            f"cue.{base}.{cue}"
            for base, cue in expected_spoken_cues
            if base.startswith(("uni05B", "uni05C7"))
            and cue not in ("dagesh_chazak", "furtive_patah")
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


def test_all_27_consonants_and_niqqud_coverage(hb_font: hb.Font) -> None:
    """Verify 100% consonant (all 27) and niqqud coverage, plus vav 3-way and shin/sin split."""
    # Every one of the 27 Hebrew consonants (U+05D0..U+05EA) receives a cue when vocalized
    all_27 = [chr(cp) for cp in range(0x05D0, 0x05EB)]
    assert len(all_27) == 27
    for ch in all_27:
        sample = f"{ch}\u05b7"  # consonant + patah (so alef/he/vav are consonantal)
        shaped, _ = _shape_rtl(hb_font, sample)
        glyph_names = [g[1] for g in shaped]
        assert any(
            gn.startswith(f"uni{ord(ch):04X}.") for gn in glyph_names
        ), f"Consonant {ch!r} (U+{ord(ch):04X}) received no cue: {glyph_names}"

    # Final kaf with dagesh -> hard k; without dagesh -> base_final_kaf (kh)
    kaf_hard = [g[1] for g in _shape_rtl(hb_font, "ךָּ")[0]]
    assert "uni05DA.begadkefat_hard_k" in kaf_hard
    assert "uni05B8.base_qamats.kafsofit" in kaf_hard
    kaf_soft = [g[1] for g in _shape_rtl(hb_font, "לְךָ")[0]]
    assert "uni05DA.base_final_kaf" in kaf_soft
    assert "uni05B8.base_qamats.kafsofit" in kaf_soft

    # Bare shin gets base_shin; dotted shin/sin suppress base_shin (no double cue)
    assert "uni05E9.base_shin" in [g[1] for g in _shape_rtl(hb_font, "ש")[0]]
    shin_dotted = [g[1] for g in _shape_rtl(hb_font, "שׁ")[0]]
    assert "uni05C1.shin_sh" in shin_dotted and "uni05E9.base_shin" not in shin_dotted
    sin_dotted = [g[1] for g in _shape_rtl(hb_font, "שׂ")[0]]
    assert "uni05C2.sin_s" in sin_dotted and "uni05E9.base_shin" not in sin_dotted

    # 3-way vav split: shuruq (oo only), holam male (oh only), consonantal vav (v + vowel/2x)
    shuruq = [g[1] for g in _shape_rtl(hb_font, "וּ")[0]]
    assert "uni05BC.base_shuruq" in shuruq and "uni05D5.base_vav" not in shuruq

    holam_male = [g[1] for g in _shape_rtl(hb_font, "וֹ")[0]]
    assert "uni05B9.base_holam.vav" in holam_male and "uni05D5.base_vav" not in holam_male

    vav_geminated = [g[1] for g in _shape_rtl(hb_font, "צִוָּה")[0]]
    assert "uni05D5.base_vav" in vav_geminated
    assert "uni05BC.dagesh_chazak" in vav_geminated
    assert "uni05BC.base_shuruq" not in vav_geminated

    # All niqqud vowels receive their default base_* cue
    niqqud_samples = [
        ("אֱ", "uni05B1.base_hataf_segol"),
        ("אֲ", "uni05B2.base_hataf_patah"),
        ("אֳ", "uni05B3.base_hataf_qamats"),
        ("אִ", "uni05B4.base_hiriq"),
        ("אֵ", "uni05B5.base_tsere"),
        ("אֶ", "uni05B6.base_segol"),
        ("אַ", "uni05B7.base_patah"),
        ("אָ", "uni05B8.base_qamats"),
        ("אֹ", "uni05B9.base_holam"),
        ("א\u05ba", "uni05BA.base_holam"),
        ("אֻ", "uni05BB.base_qubuts"),
    ]
    for text, expected_glyph in niqqud_samples:
        glyphs = [g[1] for g in _shape_rtl(hb_font, text)[0]]
        assert expected_glyph in glyphs, f"Expected {expected_glyph} for {text!r}, got {glyphs}"


def test_gpos_compensated_uniform_vertical_baselines(hb_font: hb.Font) -> None:
    """Verify exact 0 UPM vertical baseline uniformity after HarfBuzz GPOS y_offset application."""
    with TTFont(TTF_PATH) as font:
        glyf = font["glyf"]

        def rendered_cue_y(text: str, prefix: str) -> tuple[int, int, int]:
            shaped, _ = _shape_rtl(hb_font, text)
            for _, gn, _, _, yo in shaped:
                if gn.startswith(prefix):
                    cue_g = glyf[f"cue.{gn}"]
                    cue_g.recalcBounds(glyf)
                    return (cue_g.yMin + yo, cue_g.yMax + yo, yo)
            raise AssertionError(f"Glyph matching {prefix!r} not found in {text!r}: {shaped}")

        # 1. Final kaf (baseY = +409) below-niqqud cue lands at exact same Y as normal qamats
        ref_qamats_ymin, ref_qamats_ymax, ref_yo = rendered_cue_y("בָּרָא", "uni05B8.base_qamats")
        kaf_qamats_ymin, kaf_qamats_ymax, kaf_yo = rendered_cue_y(
            "לְךָ", "uni05B8.base_qamats.kafsofit"
        )
        assert ref_yo == 0
        assert kaf_yo == 409
        assert (kaf_qamats_ymin, kaf_qamats_ymax) == (ref_qamats_ymin, ref_qamats_ymax), (
            f"kafsofit qamats Y mismatch: {(kaf_qamats_ymin, kaf_qamats_ymax)} != "
            f"{(ref_qamats_ymin, ref_qamats_ymax)}"
        )

        # 2. dagesh_chazak on צ (-57), ש (+12), ל (+25), י (+108) lands at exact same Y as ו (0)
        ref_chazak = rendered_cue_y("צִוָּה", "uni05BC.dagesh_chazak")
        assert ref_chazak[2] == 0
        for sample, expected_yo in [
            ("בָּצֶּק", -57),
            ("הַשָּׁמַיִם", 12),
            ("הַלַּיְלָה", 25),
            ("וַיִּקְרָא", 108),
        ]:
            ymin, ymax, yo = rendered_cue_y(sample, "uni05BC.dagesh_chazak")
            assert yo == expected_yo, f"Unexpected y_offset for {sample!r}: {yo} != {expected_yo}"
            assert (ymin, ymax) == (ref_chazak[0], ref_chazak[1]), (
                f"dagesh_chazak Y wobble on {sample!r}: {(ymin, ymax)} != {ref_chazak[:2]}"
            )


def test_genesis_1_1_zero_horizontal_cue_collisions(hb_font: hb.Font) -> None:
    """Verify zero horizontal cue collisions across all 3 lanes on Genesis 1:1."""
    genesis_1_1 = "בְּרֵאשִׁית בָּרָא אֱלֹהִים אֵת הַשָּׁמַיִם וְאֵת הָאָרֶץ׃"
    shaped, _ = _shape_rtl(hb_font, genesis_1_1)
    with TTFont(TTF_PATH) as font:
        glyf = font["glyf"]
        x = 0
        lanes: dict[str, list[tuple[int, int, str, int]]] = {
            "above": [],
            "upper": [],
            "below": [],
        }
        for cl, gn, xa, xo, yo in shaped:
            cue_name = f"cue.{gn}"
            if cue_name in glyf:
                g = glyf[cue_name]
                g.recalcBounds(glyf)
                x0 = x + xo + g.xMin
                x1 = x + xo + g.xMax
                y0 = yo + g.yMin
                lane = "upper" if y0 > 1200 else ("above" if y0 > 0 else "below")
                lanes[lane].append((x0, x1, gn, cl))
            x += xa

        assert len(lanes["above"]) == 26
        assert len(lanes["below"]) == 18
        for lane, boxes in lanes.items():
            boxes.sort()
            for (a0, a1, ag, acl), (b0, b1, bg, bcl) in zip(boxes, boxes[1:], strict=False):
                gap = b0 - a1
                assert gap >= 0, (
                    f"Horizontal collision in {lane} lane (gap={gap}): "
                    f"{ag} (cl={acl}, [{a0}..{a1}]) vs {bg} (cl={bcl}, [{b0}..{b1}])"
                )

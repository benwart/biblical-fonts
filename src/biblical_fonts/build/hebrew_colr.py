"""Color-first COLR v0 / CPAL v1 builder, furtive-patah arrow, and GPOS MarkBasePos propagation."""

from __future__ import annotations

import copy
import math
from dataclasses import dataclass

from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

FOREGROUND_COLOR_INDEX = 0xFFFF
PRIMARY_ACCENT_INDEX = 0
MUTED_SILENT_INDEX = 1
SECONDARY_ACCENT_INDEX = 2

MICRO_CUE_SCALE = 0.42
MICRO_CUE_TRACKING = 26

ABOVE_CONSONANT_BASELINE_Y = 930
UPPER_STAGGERED_BASELINE_Y = 1310
BELOW_NIQQUD_BASELINE_Y = -640

HEBREW_CUE_TEXT_LABELS: dict[str, tuple[str, int]] = {
    # Above consonant lane (baseline_y = 930)
    "begadkefat_hard_b": ("b", ABOVE_CONSONANT_BASELINE_Y),
    "begadkefat_soft_v": ("v", ABOVE_CONSONANT_BASELINE_Y),
    "begadkefat_hard_k": ("k", ABOVE_CONSONANT_BASELINE_Y),
    "begadkefat_soft_kh": ("kh", ABOVE_CONSONANT_BASELINE_Y),
    "begadkefat_hard_p": ("p", ABOVE_CONSONANT_BASELINE_Y),
    "begadkefat_soft_f": ("f", ABOVE_CONSONANT_BASELINE_Y),
    "shin_sh": ("sh", ABOVE_CONSONANT_BASELINE_Y),
    "sin_s": ("s", ABOVE_CONSONANT_BASELINE_Y),
    # Upper-staggered lane (baseline_y = 1310)
    "dagesh_chazak": ("2x", UPPER_STAGGERED_BASELINE_Y),
    # Below niqqud lane (baseline_y = -640)
    "sheva_vocal": ("eh", BELOW_NIQQUD_BASELINE_Y),
    "qamats_gadol": ("ah", BELOW_NIQQUD_BASELINE_Y),
    "qamats_qatan": ("o", BELOW_NIQQUD_BASELINE_Y),
    "furtive_patah": ("a", BELOW_NIQQUD_BASELINE_Y),
}

PALETTE_TYPES = [
    0x0002,  # Palette 0: Dark (USABLE_WITH_DARK_BACKGROUND)
    0x0001,  # Palette 1: Light (USABLE_WITH_LIGHT_BACKGROUND)
    0x0003,  # Palette 2: Hints Off (USABLE_WITH_LIGHT_BACKGROUND | DARK_BACKGROUND)
]


def _rgba(hex_rgba: str) -> tuple[float, float, float, float]:
    raw = hex_rgba.lstrip("#")
    return (
        int(raw[0:2], 16) / 255.0,
        int(raw[2:4], 16) / 255.0,
        int(raw[4:6], 16) / 255.0,
        int(raw[6:8], 16) / 255.0,
    )


# 3 palettes x 3 color entries: [Primary Accent, Muted Silent, Secondary Accent]
HEBREW_CPAL_PALETTES: list[list[tuple[float, float, float, float]]] = [
    [
        _rgba("#F5A524FF"),  # Primary Accent (Dark Amber)
        _rgba("#64748BFF"),  # Muted Silent (Slate)
        _rgba("#38BDF8FF"),  # Secondary Accent (Sky)
    ],
    [
        _rgba("#C8750BFF"),  # Primary Accent (Light Ochre)
        _rgba("#64748BFF"),  # Muted Silent (Slate)
        _rgba("#0284C7FF"),  # Secondary Accent (Deep Sky)
    ],
    [
        _rgba("#00000000"),  # Hints Off (Transparent)
        _rgba("#00000000"),
        _rgba("#00000000"),
    ],
]

CUE_COLOR_INDEX: dict[str, int] = {
    "sheva_vocal": PRIMARY_ACCENT_INDEX,
    "qamats_qatan": PRIMARY_ACCENT_INDEX,
    "begadkefat_hard_b": PRIMARY_ACCENT_INDEX,
    "begadkefat_hard_k": PRIMARY_ACCENT_INDEX,
    "begadkefat_hard_p": PRIMARY_ACCENT_INDEX,
    "dagesh_chazak": PRIMARY_ACCENT_INDEX,
    "shin_sh": PRIMARY_ACCENT_INDEX,
    "furtive_patah": PRIMARY_ACCENT_INDEX,
    "sheva_silent": MUTED_SILENT_INDEX,
    "quiescent_alef": MUTED_SILENT_INDEX,
    "silent_final_he": MUTED_SILENT_INDEX,
    "qamats_gadol": SECONDARY_ACCENT_INDEX,
    "begadkefat_soft_v": SECONDARY_ACCENT_INDEX,
    "begadkefat_soft_kh": SECONDARY_ACCENT_INDEX,
    "begadkefat_soft_f": SECONDARY_ACCENT_INDEX,
    "sin_s": SECONDARY_ACCENT_INDEX,
}


@dataclass(frozen=True)
class HebrewCueGlyphSpec:
    """Declarative specification for a substituted Hebrew glyph and its COLR layers."""

    base_glyph: str
    target_glyph: str
    cue_id: str | None  # None for .suppressed pass-through clones
    is_mark: bool


def _add_glyph_to_font(font: TTFont, name: str, glyph, advance_width: int, lsb: int) -> None:
    glyf = font["glyf"]
    if name not in glyf:
        glyph_order = font.getGlyphOrder()
        glyph_order.append(name)
        font.setGlyphOrder(glyph_order)
    glyf[name] = glyph
    glyf[name].recalcBounds(glyf)
    font["hmtx"][name] = (advance_width, lsb)


def _draw_furtive_patah_arrow(pen: TTGlyphPen, center_x: float) -> None:
    """Draw a geometric left-pointing arrow below patah (y = -210..-155)."""
    cx = round(center_x)
    tip_x = cx - 65
    head_x = cx - 21
    tail_x = cx + 65
    mid_y = -182
    top_y = -155
    bot_y = -210
    shaft_top = -176
    shaft_bot = -188

    pen.moveTo((tip_x, mid_y))
    pen.lineTo((head_x, top_y))
    pen.lineTo((head_x, shaft_top))
    pen.lineTo((tail_x, shaft_top))
    pen.lineTo((tail_x, shaft_bot))
    pen.lineTo((head_x, shaft_bot))
    pen.lineTo((head_x, bot_y))
    pen.closePath()


def _draw_micro_text_into_pen(
    pen: TTGlyphPen,
    latin_font: TTFont,
    label: str,
    center_x: float,
    baseline_y: float,
) -> None:
    """Draw scaled Latin micro-text glyphs from latin_font centered at center_x."""
    cmap = latin_font.getBestCmap()
    glyph_set = latin_font.getGlyphSet()
    hmtx = latin_font["hmtx"]

    char_glyphs = [cmap[ord(ch)] for ch in label]
    total_width = 0.0
    for idx, gname in enumerate(char_glyphs):
        total_width += hmtx[gname][0] * MICRO_CUE_SCALE
        if idx < len(char_glyphs) - 1:
            total_width += MICRO_CUE_TRACKING

    cursor_x = center_x - total_width / 2.0
    for idx, gname in enumerate(char_glyphs):
        rec = DecomposingRecordingPen(glyph_set)
        glyph_set[gname].draw(rec)
        rec.replay(
            TransformPen(
                pen,
                (MICRO_CUE_SCALE, 0, 0, MICRO_CUE_SCALE, round(cursor_x), round(baseline_y)),
            )
        )
        cursor_x += hmtx[gname][0] * MICRO_CUE_SCALE
        if idx < len(char_glyphs) - 1:
            cursor_x += MICRO_CUE_TRACKING


def _build_cue_label_glyph(
    font: TTFont,
    latin_font: TTFont,
    base_glyph: str,
    cue_id: str,
    *,
    is_mark: bool,
) -> str:
    """Create non-encoded cue.<base_glyph>.<cue_id> outline centered on base_glyph."""
    layer_name = f"cue.{base_glyph}.{cue_id}"
    if layer_name in font["glyf"]:
        return layer_name

    glyf = font["glyf"]
    base = glyf[base_glyph]
    base.recalcBounds(glyf)
    center_x = (base.xMin + base.xMax) / 2.0

    label, baseline_y = HEBREW_CUE_TEXT_LABELS[cue_id]
    pen = TTGlyphPen(None)
    if cue_id == "furtive_patah":
        _draw_furtive_patah_arrow(pen, center_x)
    _draw_micro_text_into_pen(pen, latin_font, label, center_x, baseline_y)

    glyph = pen.glyph()
    glyph.recalcBounds(glyf)
    advance_width = 0 if is_mark else font["hmtx"][base_glyph][0]
    lsb = glyph.xMin if glyph.numberOfContours != 0 else 0
    _add_glyph_to_font(font, layer_name, glyph, advance_width, lsb)
    return layer_name


def build_hebrew_cue_glyphs_and_color_tables(
    font: TTFont,
    specs: list[HebrewCueGlyphSpec],
    latin_font: TTFont,
) -> None:
    """Create substituted Hebrew glyphs, COLR v0, CPAL v1, GDEF/GPOS propagation, and metrics."""
    glyf = font["glyf"]
    hmtx = font["hmtx"]
    color_glyphs: dict[str, list[tuple[str, int]]] = {}

    for spec in specs:
        base_width, base_lsb = hmtx[spec.base_glyph]
        cloned = copy.deepcopy(glyf[spec.base_glyph])
        _add_glyph_to_font(font, spec.target_glyph, cloned, base_width, base_lsb)

        if spec.cue_id is None:
            # Suppressed pass-through clone: no COLR layers
            continue

        color_idx = CUE_COLOR_INDEX[spec.cue_id]
        layers: list[tuple[str, int]] = [
            (spec.base_glyph, FOREGROUND_COLOR_INDEX),
            (spec.base_glyph, color_idx),
        ]
        if spec.cue_id in HEBREW_CUE_TEXT_LABELS:
            cue_layer = _build_cue_label_glyph(
                font,
                latin_font,
                spec.base_glyph,
                spec.cue_id,
                is_mark=spec.is_mark,
            )
            layers.append((cue_layer, color_idx))

        color_glyphs[spec.target_glyph] = layers

    font["COLR"] = buildCOLR(color_glyphs, version=0)
    font["CPAL"] = buildCPAL(HEBREW_CPAL_PALETTES, paletteTypes=PALETTE_TYPES)
    _propagate_gdef_and_gpos(font, specs)
    _update_hebrew_vertical_metrics(font)


def _propagate_gdef_and_gpos(font: TTFont, specs: list[HebrewCueGlyphSpec]) -> None:
    """Propagate GDEF GlyphClassDef and GPOS MarkBasePos + PairPos to all cloned glyphs."""
    base_to_targets: dict[str, list[str]] = {}
    for spec in specs:
        base_to_targets.setdefault(spec.base_glyph, []).append(spec.target_glyph)

    if "GDEF" in font and getattr(font["GDEF"].table, "GlyphClassDef", None):
        class_defs = font["GDEF"].table.GlyphClassDef.classDefs
        for spec in specs:
            if spec.base_glyph in class_defs:
                class_defs[spec.target_glyph] = class_defs[spec.base_glyph]
            else:
                class_defs[spec.target_glyph] = 3 if spec.is_mark else 1

    if "GPOS" not in font:
        return

    glyph_order_idx = {g: i for i, g in enumerate(font.getGlyphOrder())}
    gpos = font["GPOS"].table
    if not gpos.LookupList:
        return

    for lookup in gpos.LookupList.Lookup:
        for raw_st in lookup.SubTable:
            st = getattr(raw_st, "ExtSubTable", raw_st)
            st_name = type(st).__name__
            if st_name == "MarkBasePos" and st.Format == 1:
                _propagate_mark_base_pos(st, base_to_targets, glyph_order_idx)
            elif st_name == "PairPos":
                _propagate_pair_pos(st, base_to_targets, glyph_order_idx)


def _propagate_mark_base_pos(
    st,
    base_to_targets: dict[str, list[str]],
    glyph_order_idx: dict[str, int],
) -> None:
    """Clone BaseArray and MarkArray entries in a Format 1 MarkBasePos subtable."""
    # 1. Propagate BaseCoverage + BaseArray.BaseRecord
    base_records = dict(zip(st.BaseCoverage.glyphs, st.BaseArray.BaseRecord, strict=True))
    base_changed = False
    for base, targets in base_to_targets.items():
        if base in base_records:
            for target in targets:
                if target not in base_records:
                    base_records[target] = copy.deepcopy(base_records[base])
                    base_changed = True
    if base_changed:
        sorted_bases = sorted(base_records.keys(), key=glyph_order_idx.__getitem__)
        st.BaseCoverage.glyphs = sorted_bases
        st.BaseArray.BaseRecord = [base_records[g] for g in sorted_bases]
        st.BaseArray.BaseCount = len(sorted_bases)

    # 2. Propagate MarkCoverage + MarkArray.MarkRecord
    mark_records = dict(zip(st.MarkCoverage.glyphs, st.MarkArray.MarkRecord, strict=True))
    mark_changed = False
    for base, targets in base_to_targets.items():
        if base in mark_records:
            for target in targets:
                if target not in mark_records:
                    mark_records[target] = copy.deepcopy(mark_records[base])
                    mark_changed = True
    if mark_changed:
        sorted_marks = sorted(mark_records.keys(), key=glyph_order_idx.__getitem__)
        st.MarkCoverage.glyphs = sorted_marks
        st.MarkArray.MarkRecord = [mark_records[g] for g in sorted_marks]
        st.MarkArray.MarkCount = len(sorted_marks)


def _propagate_pair_pos(
    st,
    base_to_targets: dict[str, list[str]],
    glyph_order_idx: dict[str, int],
) -> None:
    """Propagate Format 1 and Format 2 PairPos kerning records."""
    if st.Format == 2:
        cov = set(st.Coverage.glyphs)
        c1 = st.ClassDef1.classDefs
        c2 = st.ClassDef2.classDefs
        for base, targets in base_to_targets.items():
            if base in cov:
                cov.update(targets)
            if base in c1:
                for target in targets:
                    c1[target] = c1[base]
            if base in c2:
                for target in targets:
                    c2[target] = c2[base]
        st.Coverage.glyphs = sorted(cov, key=glyph_order_idx.__getitem__)
    elif st.Format == 1:
        for pair_set in st.PairSet:
            extra_records = []
            for rec in pair_set.PairValueRecord:
                if rec.SecondGlyph in base_to_targets:
                    for target in base_to_targets[rec.SecondGlyph]:
                        cloned_rec = copy.deepcopy(rec)
                        cloned_rec.SecondGlyph = target
                        extra_records.append(cloned_rec)
            if extra_records:
                pair_set.PairValueRecord.extend(extra_records)
                pair_set.PairValueRecord.sort(key=lambda r: glyph_order_idx[r.SecondGlyph])
                pair_set.PairValueCount = len(pair_set.PairValueRecord)

        pairs_by_first = dict(zip(st.Coverage.glyphs, st.PairSet, strict=True))
        for base, targets in base_to_targets.items():
            if base in pairs_by_first:
                for target in targets:
                    pairs_by_first[target] = copy.deepcopy(pairs_by_first[base])
        sorted_first = sorted(pairs_by_first.keys(), key=glyph_order_idx.__getitem__)
        st.Coverage.glyphs = sorted_first
        st.PairSet = [pairs_by_first[g] for g in sorted_first]
        st.PairSetCount = len(st.PairSet)


def _update_hebrew_vertical_metrics(font: TTFont) -> None:
    """Recompute ascender and descender from actual glyph bounds with USE_TYPO_METRICS."""
    glyf = font["glyf"]
    max_y = 0
    min_y = 0
    for glyph_name in font.getGlyphOrder():
        glyph = glyf[glyph_name]
        if glyph.numberOfContours != 0:
            glyph.recalcBounds(glyf)
            if glyph.yMax > max_y:
                max_y = glyph.yMax
            if glyph.yMin < min_y:
                min_y = glyph.yMin

    os2 = font["OS/2"]
    hhea = font["hhea"]

    target_asc = max(os2.sTypoAscender, math.ceil((max_y + 60) / 50) * 50)
    target_desc = min(os2.sTypoDescender, math.floor((min_y - 60) / 50) * 50, -350)

    os2.version = max(os2.version, 4)
    os2.sTypoAscender = target_asc
    os2.sTypoDescender = target_desc
    os2.usWinAscent = max(os2.usWinAscent, target_asc)
    os2.usWinDescent = max(os2.usWinDescent, abs(target_desc))
    os2.sTypoLineGap = 0
    os2.fsSelection |= 1 << 7  # USE_TYPO_METRICS

    hhea.ascender = target_asc
    hhea.descender = target_desc
    hhea.lineGap = 0

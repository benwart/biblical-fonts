"""Micro phonetic cue glyph synthesis, COLR v0 / CPAL v1 tables, and vertical metrics."""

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
CUE_ACCENT_INDEX = 0
MUTED_SILENT_INDEX = 1

MICRO_CUE_SCALE = 0.46
MICRO_CUE_TRACKING = 28
STRESS_BAR_WIDTH = 200
STRESS_BAR_HEIGHT = 56
STRESS_BAR_GAP = 60
LOW_GLYPH_THRESHOLD_OFFSET = 40
LOW_GLYPH_CUE_OFFSET = 165
TALL_GLYPH_CUE_OFFSET = 145
DUAL_CUE_EXTRA_OFFSET = 165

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


LECTIO_CPAL_PALETTES: list[list[tuple[float, float, float, float]]] = [
    [_rgba("#F5A524FF"), _rgba("#64748BFF")],  # Palette 0: Dark Amber + Muted Slate
    [_rgba("#C8750BFF"), _rgba("#64748BFF")],  # Palette 1: Light Ochre + Muted Slate
    [_rgba("#00000000"), _rgba("#00000000")],  # Palette 2: Hints Off (Transparent)
]

# Horizontal placement mode for each cue_id
NARROW_SECOND_DIGRAPH_CUES = frozenset({"ti_ts", "ch_k", "ph_f", "th_t"})
WIDE_DIGRAPH_CUES = frozenset({"xc_ksh", "sc_sh", "cc_tch", "gn_ny"})
DIPHTHONG_DIGRAPH_BASES = frozenset({"a", "aacute", "A", "Aacute", "o", "oacute", "O", "Oacute"})

CUE_TEXT_LABELS: dict[str, str] = {
    "c_ch": "ch",
    "g_j": "j",
    "sc_sh": "sh",
    "xc_ksh": "ksh",
    "cc_tch": "tch",
    "gn_ny": "ny",
    "ti_ts": "ts",
    "ch_k": "k",
    "ph_f": "f",
    "th_t": "t",
    "h_hard_k": "k",
    "ae_e": "e",
    "oe_e": "e",
}


@dataclass(frozen=True)
class CueGlyphSpec:
    """Declarative specification for a substituted glyph and its COLR layers."""

    base_glyph: str
    target_glyph: str
    cues: tuple[str, ...]  # empty for suppressed pass-through glyphs


def _add_glyph_to_font(font: TTFont, name: str, glyph, advance_width: int, lsb: int) -> None:
    glyf = font["glyf"]
    if name not in glyf:
        glyph_order = font.getGlyphOrder()
        glyph_order.append(name)
        font.setGlyphOrder(glyph_order)
    glyf[name] = glyph
    glyf[name].recalcBounds(glyf)
    font["hmtx"][name] = (advance_width, lsb)


def _add_cmap_mapping(font: TTFont, codepoint: int, glyph_name: str) -> None:
    for table in font["cmap"].tables:
        if table.isUnicode():
            table.cmap[codepoint] = glyph_name


def ensure_aeacute_glyphs(font: TTFont) -> None:
    """Synthesize aeacute (U+01FD) and AEacute (U+01FC) if absent from upstream cmap."""
    cmap = font.getBestCmap()
    glyf = font["glyf"]
    glyph_set = font.getGlyphSet()
    acute_name = cmap.get(0x0301)
    if not acute_name:
        return

    acute_glyph = glyf[acute_name]
    acute_glyph.recalcBounds(glyf)
    acute_center_x = (acute_glyph.xMin + acute_glyph.xMax) / 2.0
    acute_bottom = acute_glyph.yMin

    targets = [
        (0x01FD, "aeacute", cmap[ord("æ")], 75),
        (0x01FC, "AEacute", cmap[ord("Æ")], 70),
    ]
    for codepoint, glyph_name, base_name, gap in targets:
        if codepoint in cmap:
            continue
        base_glyph = glyf[base_name]
        base_glyph.recalcBounds(glyf)
        advance_width, lsb = font["hmtx"][base_name]

        pen = TTGlyphPen(None)
        rec_base = DecomposingRecordingPen(glyph_set)
        glyph_set[base_name].draw(rec_base)
        rec_base.replay(pen)

        dx = round((base_glyph.xMin + base_glyph.xMax) / 2.0 - acute_center_x)
        dy = round(base_glyph.yMax + gap - acute_bottom)
        rec_acute = DecomposingRecordingPen(glyph_set)
        glyph_set[acute_name].draw(rec_acute)
        rec_acute.replay(TransformPen(pen, (1, 0, 0, 1, dx, dy)))

        _add_glyph_to_font(font, glyph_name, pen.glyph(), advance_width, lsb)
        _add_cmap_mapping(font, codepoint, glyph_name)


def _build_micro_text_glyph(
    font: TTFont,
    label: str,
    center_x: float,
    baseline_y: float,
):
    cmap = font.getBestCmap()
    glyph_set = font.getGlyphSet()
    hmtx = font["hmtx"]

    char_glyphs = [cmap[ord(ch)] for ch in label]
    total_width = 0.0
    for idx, gname in enumerate(char_glyphs):
        total_width += hmtx[gname][0] * MICRO_CUE_SCALE
        if idx < len(char_glyphs) - 1:
            total_width += MICRO_CUE_TRACKING

    cursor_x = center_x - total_width / 2.0
    pen = TTGlyphPen(None)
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

    return pen.glyph()


def _build_stress_bar_glyph(center_x: float, bottom_y: float):
    half_w = STRESS_BAR_WIDTH / 2.0
    x0 = round(center_x - half_w)
    x1 = round(center_x + half_w)
    y0 = round(bottom_y)
    y1 = round(bottom_y + STRESS_BAR_HEIGHT)

    pen = TTGlyphPen(None)
    pen.moveTo((x0, y0))
    pen.lineTo((x0, y1))
    pen.lineTo((x1, y1))
    pen.lineTo((x1, y0))
    pen.closePath()
    return pen.glyph()


def _cue_center_x(base_glyph: str, base_width: int, cue_id: str) -> float:
    if cue_id in NARROW_SECOND_DIGRAPH_CUES:
        return float(base_width)
    if cue_id in WIDE_DIGRAPH_CUES:
        return round(base_width * 0.9)
    if cue_id in ("ae_e", "oe_e") and base_glyph in DIPHTHONG_DIGRAPH_BASES:
        return round(base_width * 0.9)
    return base_width / 2.0


def _cue_baseline_y(font: TTFont, base_glyph: str, cue_id: str, *, is_dual: bool) -> float:
    glyf = font["glyf"]
    glyph = glyf[base_glyph]
    glyph.recalcBounds(glyf)
    x_height = font["OS/2"].sxHeight

    if cue_id == "acute_stress":
        return float(glyph.yMax + STRESS_BAR_GAP)
    if is_dual:
        return float(glyph.yMax + DUAL_CUE_EXTRA_OFFSET)
    if glyph.yMax <= x_height + LOW_GLYPH_THRESHOLD_OFFSET:
        return float(x_height + LOW_GLYPH_CUE_OFFSET)
    return float(glyph.yMax + TALL_GLYPH_CUE_OFFSET)


def _create_cue_layer_glyph(
    font: TTFont,
    base_glyph: str,
    cue_id: str,
    *,
    is_dual: bool = False,
) -> str:
    layer_name = f"cue.{base_glyph}.{cue_id}"
    if is_dual and cue_id != "acute_stress":
        layer_name = f"cue.{base_glyph}.{cue_id}.stacked"
    if layer_name in font["glyf"]:
        return layer_name

    base_width, _ = font["hmtx"][base_glyph]
    center_x = _cue_center_x(base_glyph, base_width, cue_id)
    baseline_y = _cue_baseline_y(font, base_glyph, cue_id, is_dual=is_dual)

    if cue_id == "acute_stress":
        glyph = _build_stress_bar_glyph(center_x, baseline_y)
    else:
        label = CUE_TEXT_LABELS[cue_id]
        glyph = _build_micro_text_glyph(font, label, center_x, baseline_y)

    glyph.recalcBounds(font["glyf"])
    lsb = glyph.xMin if glyph.numberOfContours != 0 else 0
    _add_glyph_to_font(font, layer_name, glyph, base_width, lsb)
    return layer_name


def build_cue_glyphs_and_color_tables(font: TTFont, specs: list[CueGlyphSpec]) -> None:
    """Create substituted glyphs, micro cue layers, COLR v0, CPAL v1, and vertical metrics."""
    glyf = font["glyf"]
    hmtx = font["hmtx"]
    color_glyphs: dict[str, list[tuple[str, int]]] = {}

    for spec in specs:
        base_width, base_lsb = hmtx[spec.base_glyph]
        cloned = copy.deepcopy(glyf[spec.base_glyph])
        _add_glyph_to_font(font, spec.target_glyph, cloned, base_width, base_lsb)

        if not spec.cues:
            continue

        if spec.cues == ("h_silent",):
            color_glyphs[spec.target_glyph] = [
                (spec.base_glyph, FOREGROUND_COLOR_INDEX),
                (spec.base_glyph, MUTED_SILENT_INDEX),
            ]
            continue

        is_dual = len(spec.cues) > 1
        layers: list[tuple[str, int]] = [(spec.base_glyph, FOREGROUND_COLOR_INDEX)]
        for cue_id in spec.cues:
            layer_name = _create_cue_layer_glyph(
                font,
                spec.base_glyph,
                cue_id,
                is_dual=is_dual,
            )
            layers.append((layer_name, CUE_ACCENT_INDEX))
        color_glyphs[spec.target_glyph] = layers

    font["COLR"] = buildCOLR(color_glyphs, version=0)
    font["CPAL"] = buildCPAL(LECTIO_CPAL_PALETTES, paletteTypes=PALETTE_TYPES)
    _propagate_gpos_kerning_and_gdef(font, specs)
    _update_vertical_metrics(font)


def _propagate_gpos_kerning_and_gdef(font: TTFont, specs: list[CueGlyphSpec]) -> None:
    """Copy GDEF glyph classes and GPOS PairPos kerning from base glyphs to cued clones."""
    base_to_targets: dict[str, list[str]] = {}
    for spec in specs:
        base_to_targets.setdefault(spec.base_glyph, []).append(spec.target_glyph)

    if "GDEF" in font and getattr(font["GDEF"].table, "GlyphClassDef", None):
        class_defs = font["GDEF"].table.GlyphClassDef.classDefs
        for base, targets in base_to_targets.items():
            if base in class_defs:
                for target in targets:
                    class_defs[target] = class_defs[base]

    if "GPOS" not in font:
        return

    glyph_order_idx = {g: i for i, g in enumerate(font.getGlyphOrder())}
    gpos = font["GPOS"].table
    if not gpos.LookupList:
        return

    for lookup in gpos.LookupList.Lookup:
        for raw_st in lookup.SubTable:
            st = getattr(raw_st, "ExtSubTable", raw_st)
            if type(st).__name__ != "PairPos":
                continue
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
                # Duplicate second-glyph PairValueRecords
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
                        pair_set.PairValueRecord.sort(
                            key=lambda r: glyph_order_idx[r.SecondGlyph]
                        )
                        pair_set.PairValueCount = len(pair_set.PairValueRecord)

                # Duplicate first-glyph Coverage + PairSet entries
                pairs_by_first = dict(zip(st.Coverage.glyphs, st.PairSet, strict=True))
                for base, targets in base_to_targets.items():
                    if base in pairs_by_first:
                        for target in targets:
                            pairs_by_first[target] = copy.deepcopy(pairs_by_first[base])
                sorted_first = sorted(pairs_by_first.keys(), key=glyph_order_idx.__getitem__)
                st.Coverage.glyphs = sorted_first
                st.PairSet = [pairs_by_first[g] for g in sorted_first]
                st.PairSetCount = len(st.PairSet)


def _update_vertical_metrics(font: TTFont) -> None:
    glyf = font["glyf"]
    max_y = 0
    for glyph_name in font.getGlyphOrder():
        glyph = glyf[glyph_name]
        if glyph.numberOfContours != 0:
            glyph.recalcBounds(glyf)
            if glyph.yMax > max_y:
                max_y = glyph.yMax

    orig_typo_asc = font["OS/2"].sTypoAscender
    target_asc = max(orig_typo_asc, math.ceil((max_y + 40) / 50) * 50)

    font["OS/2"].version = max(font["OS/2"].version, 4)
    font["OS/2"].sTypoAscender = target_asc
    font["hhea"].ascender = target_asc
    font["OS/2"].usWinAscent = target_asc
    font["OS/2"].sTypoLineGap = 0
    font["hhea"].lineGap = 0
    font["OS/2"].fsSelection |= 1 << 7  # USE_TYPO_METRICS

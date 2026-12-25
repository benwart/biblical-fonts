"""Compile specs/hebrew/rules.yaml into HarfBuzz-RTL OpenType FEA (ccmp + calt)."""

from __future__ import annotations

import copy
import unicodedata

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont

from biblical_fonts.build.hebrew_colr import HebrewCueGlyphSpec
from biblical_fonts.specs.schema import RuleSpec

_HEBREW_PRES_START = 0xFB1D
_HEBREW_PRES_END = 0xFB4F

_BASE_CLASS_ORDER = (
    "CONSONANT",
    "BEGADKEFAT_6",
    "NON_BEGADKEFAT_CHAZAK",
    "CLOSING_CONSONANT_MAQAF",
    "FURTIVE_GUTTURAL_BARE",
    "HATEF",
    "SHORT_VOWEL",
    "LONG_VOWEL",
    "SHIN_SIN_DOT",
    "TE_AMIM",
)

# Optional mark prefixes between a consonant and sheva in HarfBuzz logical order:
# CONSONANT -> SHIN/SIN DOT? -> DAGESH? -> VOWEL/SHEVA -> METEG?
_OPT_PRE_VOWEL_MARKS: tuple[tuple[str, ...], ...] = (
    (),
    ("@SHIN_SIN_DOT",),
    ("uni05BC",),
    ("@SHIN_SIN_DOT", "uni05BC"),
)


def _hb_mark_rank(ch: str) -> int:
    """Return HarfBuzz hb-ot-shape-complex-hebrew modified combining rank."""
    cp = ord(ch)
    if cp in (0x05C1, 0x05C2):  # shin/sin dot
        return 1
    if cp == 0x05BC:  # dagesh / mappiq / shureq
        return 2
    if (0x05B0 <= cp <= 0x05BB) or cp == 0x05C7:  # vowels & sheva
        return 3
    if cp == 0x05BD:  # meteg
        return 4
    if cp == 0x05BF:  # rafe
        return 5
    return 6


def to_harfbuzz_logical_order(text: str, te_amim: frozenset[str] = frozenset()) -> str:
    """Decompose Presentation Forms, optionally strip te'amim, and sort marks to HarfBuzz order."""
    expanded: list[str] = []
    for ch in text:
        cp = ord(ch)
        if _HEBREW_PRES_START <= cp <= _HEBREW_PRES_END:
            expanded.extend(unicodedata.normalize("NFD", ch))
        else:
            expanded.append(ch)

    if te_amim:
        expanded = [ch for ch in expanded if ch not in te_amim]

    result: list[str] = []
    i = 0
    n = len(expanded)
    while i < n:
        if unicodedata.combining(expanded[i]) == 0:
            result.append(expanded[i])
            i += 1
        else:
            j = i
            while j < n and unicodedata.combining(expanded[j]) > 0:
                j += 1
            marks = expanded[i:j]
            marks.sort(key=_hb_mark_rank)
            result.extend(marks)
            i = j
    return "".join(result)


def _chars_to_glyphs(chars: list[str] | tuple[str, ...], cmap: dict[int, str]) -> list[str]:
    glyphs: list[str] = []
    seen: set[str] = set()
    for ch in chars:
        gname = cmap.get(ord(ch))
        if gname is None:
            raise ValueError(f"Character {ch!r} (U+{ord(ch):04X}) missing from font cmap")
        if gname not in seen:
            glyphs.append(gname)
            seen.add(gname)
    return glyphs


def _expand_class_ordered(rules: RuleSpec, name: str) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for entry in rules.classes[name]:
        if entry.startswith("@"):
            for item in _expand_class_ordered(rules, entry[1:]):
                if item not in seen:
                    out.append(item)
                    seen.add(item)
        else:
            if entry not in seen:
                out.append(entry)
                seen.add(entry)
    return out


def _fmt_class(name: str, glyphs: list[str]) -> str:
    return f"@{name} = [{' '.join(glyphs)}];"


def _dedupe(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        if item not in seen:
            out.append(item)
            seen.add(item)
    return out


def collect_hebrew_glyph_specs(font: TTFont) -> list[HebrewCueGlyphSpec]:
    """Return every substituted glyph required by the Lectio Hebrew OpenType pipeline."""
    cmap = font.getBestCmap()

    def g(cp: int) -> str:
        name = cmap.get(cp)
        if name is None:
            raise ValueError(f"Missing required Hebrew codepoint U+{cp:04X}")
        return name

    return [
        # Marks (GDEF Class 3)
        HebrewCueGlyphSpec(g(0x05B0), f"{g(0x05B0)}.sheva_vocal", "sheva_vocal", True),
        HebrewCueGlyphSpec(g(0x05B0), f"{g(0x05B0)}.sheva_silent", "sheva_silent", True),
        HebrewCueGlyphSpec(g(0x05B0), f"{g(0x05B0)}.suppressed", None, True),
        HebrewCueGlyphSpec(g(0x05B8), f"{g(0x05B8)}.qamats_qatan", "qamats_qatan", True),
        HebrewCueGlyphSpec(g(0x05B8), f"{g(0x05B8)}.qamats_gadol", "qamats_gadol", True),
        HebrewCueGlyphSpec(g(0x05B8), f"{g(0x05B8)}.suppressed", None, True),
        HebrewCueGlyphSpec(g(0x05C7), f"{g(0x05C7)}.qamats_qatan", "qamats_qatan", True),
        HebrewCueGlyphSpec(g(0x05BC), f"{g(0x05BC)}.dagesh_chazak", "dagesh_chazak", True),
        HebrewCueGlyphSpec(g(0x05C1), f"{g(0x05C1)}.shin_sh", "shin_sh", True),
        HebrewCueGlyphSpec(g(0x05C2), f"{g(0x05C2)}.sin_s", "sin_s", True),
        HebrewCueGlyphSpec(g(0x05B7), f"{g(0x05B7)}.furtive_patah", "furtive_patah", True),
        # Consonants (GDEF Class 1)
        HebrewCueGlyphSpec(g(0x05D1), f"{g(0x05D1)}.begadkefat_hard_b", "begadkefat_hard_b", False),
        HebrewCueGlyphSpec(g(0x05D1), f"{g(0x05D1)}.begadkefat_soft_v", "begadkefat_soft_v", False),
        HebrewCueGlyphSpec(g(0x05DB), f"{g(0x05DB)}.begadkefat_hard_k", "begadkefat_hard_k", False),
        HebrewCueGlyphSpec(
            g(0x05DB), f"{g(0x05DB)}.begadkefat_soft_kh", "begadkefat_soft_kh", False
        ),
        HebrewCueGlyphSpec(g(0x05E4), f"{g(0x05E4)}.begadkefat_hard_p", "begadkefat_hard_p", False),
        HebrewCueGlyphSpec(g(0x05E4), f"{g(0x05E4)}.begadkefat_soft_f", "begadkefat_soft_f", False),
        HebrewCueGlyphSpec(g(0x05D0), f"{g(0x05D0)}.quiescent_alef", "quiescent_alef", False),
        HebrewCueGlyphSpec(g(0x05D4), f"{g(0x05D4)}.silent_final_he", "silent_final_he", False),
    ]


def _find_nth_char_index(word: str, target_ch: str, occurrence: int) -> int:
    found = 0
    for idx, ch in enumerate(word):
        if ch == target_ch:
            found += 1
            if found == occurrence:
                return idx
    raise ValueError(f"Character {target_ch!r} occurrence {occurrence} not found in {word!r}")


def _emit_exception_lookups(
    rules: RuleSpec,
    cmap: dict[int, str],
) -> tuple[list[str], list[str]]:
    """Return (helper_single_sub_lookups, exception_calt_lookup_lines)."""
    te_amim = rules.expanded_classes["TE_AMIM"]

    # Named single-sub helper lookups invoked from chaining contextual exception rules
    helper_map: dict[tuple[str, str], str] = {
        ("uni05B8", "qamats_qatan"): "heb_sub_qamats_qatan",
        ("uni05B8", "qamats_gadol"): "heb_sub_qamats_gadol",
        ("uni05B8", "suppressed"): "heb_sub_qamats_suppressed",
        ("uni05B0", "sheva_vocal"): "heb_sub_sheva_vocal",
        ("uni05B0", "sheva_silent"): "heb_sub_sheva_silent",
        ("uni05B0", "suppressed"): "heb_sub_sheva_suppressed",
    }

    helpers: list[str] = []
    for (src_g, suffix), lk_name in helper_map.items():
        helpers.extend(
            [
                f"lookup {lk_name} {{",
                f"  sub {src_g} by {src_g}.{suffix};",
                f"}} {lk_name};",
                "",
            ]
        )

    # Order exceptions longest normalized word first, then declaration order
    ordered_exceptions = sorted(
        enumerate(rules.exceptions),
        key=lambda item: (-len(to_harfbuzz_logical_order(item[1].word, te_amim)), item[0]),
    )

    calt_lines: list[str] = []
    for _, exc in ordered_exceptions:
        hb_word = to_harfbuzz_logical_order(exc.word, te_amim)
        glyphs = [cmap[ord(ch)] for ch in hb_word]

        # Map each annotated character index -> helper lookup name
        ann_targets: dict[int, str] = {}
        for ann in exc.annotations:
            if len(ann.substring) != 1:
                raise ValueError(f"Expected single-char annotation in {exc.id}: {ann.substring!r}")
            idx = _find_nth_char_index(hb_word, ann.substring, ann.occurrence)
            src_g = glyphs[idx]
            suffix = ann.cue if ann.cue is not None else "suppressed"
            ann_targets[idx] = helper_map[(src_g, suffix)]

        if not ann_targets:
            continue

        min_idx = min(ann_targets)
        max_idx = max(ann_targets)

        # Build ignore tokens (marking span min_idx..max_idx) and sub tokens (with inline lookups)
        ignore_tokens: list[str] = []
        sub_tokens: list[str] = []
        for i, gname in enumerate(glyphs):
            if min_idx <= i <= max_idx:
                ignore_tokens.append(f"{gname}'")
                if i in ann_targets:
                    sub_tokens.append(f"{gname}' lookup {ann_targets[i]}")
                else:
                    sub_tokens.append(f"{gname}'")
            else:
                ignore_tokens.append(gname)
                sub_tokens.append(gname)

        ign_seq = " ".join(ignore_tokens)
        sub_seq = " ".join(sub_tokens)
        calt_lines.extend(
            [
                f"  lookup {exc.id} {{",
                "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
                f"    ignore sub @WORD_CHAR_ALL {ign_seq};",
                f"    ignore sub {ign_seq} @WORD_CHAR_ALL;",
                f"    sub {sub_seq};",
                f"  }} {exc.id};",
                "",
            ]
        )

    return helpers, calt_lines


def generate_hebrew_fea(font: TTFont, rules: RuleSpec) -> str:
    """Generate deterministic HarfBuzz-RTL OpenType FEA source from specs/hebrew/rules.yaml."""
    cmap = font.getBestCmap()
    glyph_order = set(font.getGlyphOrder())

    def cls(name: str) -> list[str]:
        return _chars_to_glyphs(_expand_class_ordered(rules, name), cmap)

    specs = collect_hebrew_glyph_specs(font)
    substituted_consonants = [s.target_glyph for s in specs if not s.is_mark]

    qamats_all = ["uni05B8", "uni05B8.qamats_qatan", "uni05B8.qamats_gadol", "uni05B8.suppressed"]
    qamats_qatan_explicit_all = ["uni05C7", "uni05C7.qamats_qatan"]
    sheva_all = ["uni05B0", "uni05B0.sheva_vocal", "uni05B0.sheva_silent", "uni05B0.suppressed"]
    dagesh_all = ["uni05BC", "uni05BC.dagesh_chazak"]
    shin_sin_all = ["uni05C1", "uni05C2", "uni05C1.shin_sh", "uni05C2.sin_s"]

    upstream_ccmp_marks = [
        g for g in ("uni05B1200D05BD", "uni05B2200D05BD", "uni05B3200D05BD") if g in glyph_order
    ]
    upstream_ccmp_bases = [g for g in ("uni05D505C1",) if g in glyph_order]

    any_vowel_no_sheva_all = _dedupe(
        [
            *cls("SHORT_VOWEL"),
            "uni05B7.furtive_patah",
            *cls("LONG_VOWEL"),
            *cls("HATEF"),
            *upstream_ccmp_marks,
            *qamats_all,
            *qamats_qatan_explicit_all,
        ]
    )
    any_vowel_or_sheva_all = _dedupe([*any_vowel_no_sheva_all, *sheva_all])
    heb_non_teamim_marks = _dedupe(
        [
            *any_vowel_or_sheva_all,
            *dagesh_all,
            "uni05BD",
            "uni05BF",
            *shin_sin_all,
        ]
    )
    consonant_all = _dedupe([*cls("CONSONANT"), *substituted_consonants, *upstream_ccmp_bases])
    word_char_all = _dedupe([*consonant_all, *heb_non_teamim_marks])

    lines: list[str] = [
        "languagesystem DFLT dflt;",
        "languagesystem hebr dflt;",
        "",
    ]

    for cls_name in _BASE_CLASS_ORDER:
        lines.append(_fmt_class(cls_name, cls(cls_name)))

    lines.extend(
        [
            _fmt_class("QAMATS_ALL", qamats_all),
            _fmt_class("SHEVA_ALL", sheva_all),
            _fmt_class("DAGESH_ALL", dagesh_all),
            _fmt_class("SHIN_SIN_ALL", shin_sin_all),
            _fmt_class("ANY_VOWEL_NO_SHEVA_ALL", any_vowel_no_sheva_all),
            _fmt_class("ANY_VOWEL_OR_SHEVA_ALL", any_vowel_or_sheva_all),
            _fmt_class("HEB_NON_TEAMIM_MARKS", heb_non_teamim_marks),
            _fmt_class("CONSONANT_ALL", consonant_all),
            _fmt_class("WORD_CHAR_ALL", word_char_all),
            "",
        ]
    )

    # Helper single-sub lookups (referenced by exception rules)
    helper_lookups, exception_lookups = _emit_exception_lookups(rules, cmap)
    lines.extend(helper_lookups)

    # Preserve upstream Noto Serif Hebrew ccmp ligatures
    lines.extend(
        [
            "feature ccmp {",
            "  lookup heb_upstream_ccmp_0 {",
            "    sub uni05D5 uni05C1 by uni05D505C1;",
            "  } heb_upstream_ccmp_0;",
            "",
            "  lookup heb_upstream_ccmp_1 {",
            "    lookupflag RightToLeft;",
            "    sub uni05B1 uni200D uni05BD by uni05B1200D05BD;",
            "    sub uni05B2 uni200D uni05BD by uni05B2200D05BD;",
            "    sub uni05B3 uni200D uni05BD by uni05B3200D05BD;",
            "  } heb_upstream_ccmp_1;",
            "} ccmp;",
            "",
        ]
    )

    lines.append("feature calt {")

    # 1. Step A: All 29 lexical exceptions (longest normalized word first)
    lines.extend(exception_lookups)

    # 2. Tier 1: Explicit U+05C7 and meteg-forced qamats gadol
    lines.extend(
        [
            "  lookup heb_qamats_t1_explicit {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    sub uni05C7 by uni05C7.qamats_qatan;",
            "  } heb_qamats_t1_explicit;",
            "",
            "  lookup heb_qamats_t1_meteg {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    sub uni05B8' uni05BD by uni05B8.qamats_gadol;",
            "  } heb_qamats_t1_meteg;",
            "",
        ]
    )

    # 3. Tier 1: Meteg-forced vocal sheva
    lines.append("  lookup heb_sheva_t1 {")
    lines.append("    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;")
    for opt in _OPT_PRE_VOWEL_MARKS:
        mid = f" {' '.join(opt)}" if opt else ""
        lines.append(f"    sub uni05BD @CONSONANT{mid} uni05B0' by uni05B0.sheva_vocal;")
    lines.extend(["  } heb_sheva_t1;", ""])

    # 4. Tier 2A: Qamats qatan structural contexts
    lines.extend(
        [
            "  lookup heb_qamats_t2 {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    sub uni05B8' @CLOSING_CONSONANT_MAQAF uni05BE by uni05B8.qamats_qatan;",
            "    sub uni05B8' @CONSONANT uni05B3 by uni05B8.qamats_qatan;",
            "    sub uni05B8' @CONSONANT uni05B0 by uni05B8.qamats_qatan;",
            "    sub uni05B8' @CONSONANT @SHIN_SIN_DOT uni05B0 by uni05B8.qamats_qatan;",
            "  } heb_qamats_t2;",
            "",
        ]
    )

    # 5. Tier 2B: Vocal vs. Silent Sheva (ordered by spec priority)
    lines.append("  lookup heb_sheva_t2_initial {")
    lines.append("    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;")
    for opt in _OPT_PRE_VOWEL_MARKS:
        mid = f" {' '.join(opt)}" if opt else ""
        lines.append(f"    ignore sub @WORD_CHAR_ALL @CONSONANT{mid} uni05B0';")
    for opt in _OPT_PRE_VOWEL_MARKS:
        mid = f" {' '.join(opt)}" if opt else ""
        lines.append(f"    sub @CONSONANT{mid} uni05B0' by uni05B0.sheva_vocal;")
    lines.extend(["  } heb_sheva_t2_initial;", ""])

    lines.extend(
        [
            "  lookup heb_sheva_t2_final {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    ignore sub uni05B0' @WORD_CHAR_ALL;",
            "    sub uni05B0' by uni05B0.sheva_silent;",
            "  } heb_sheva_t2_final;",
            "",
        ]
    )

    lines.append("  lookup heb_sheva_t2_consec_first {")
    lines.append("    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;")
    for opt in _OPT_PRE_VOWEL_MARKS:
        mid = f" {' '.join(opt)}" if opt else ""
        lines.append(f"    sub uni05B0' @CONSONANT{mid} uni05B0 by uni05B0.sheva_silent;")
    lines.extend(["  } heb_sheva_t2_consec_first;", ""])

    lines.append("  lookup heb_sheva_t2_consec_second {")
    lines.append("    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;")
    for opt in _OPT_PRE_VOWEL_MARKS:
        mid = f" {' '.join(opt)}" if opt else ""
        lines.append(f"    sub @SHEVA_ALL @CONSONANT{mid} uni05B0' by uni05B0.sheva_vocal;")
    lines.extend(["  } heb_sheva_t2_consec_second;", ""])

    lines.extend(
        [
            "  lookup heb_sheva_t2_dagesh_vocal {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    sub @NON_BEGADKEFAT_CHAZAK uni05BC uni05B0' by uni05B0.sheva_vocal;",
            "    sub @NON_BEGADKEFAT_CHAZAK @SHIN_SIN_DOT uni05BC uni05B0' by uni05B0.sheva_vocal;",
            (
                "    sub @ANY_VOWEL_NO_SHEVA_ALL @BEGADKEFAT_6 uni05BC uni05B0' "
                "by uni05B0.sheva_vocal;"
            ),
            "    sub uni05D5 uni05BC @BEGADKEFAT_6 uni05BC uni05B0' by uni05B0.sheva_vocal;",
            "  } heb_sheva_t2_dagesh_vocal;",
            "",
        ]
    )

    lines.append("  lookup heb_sheva_t2_after_long {")
    lines.append("    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;")
    for opt in _OPT_PRE_VOWEL_MARKS:
        mid = f" {' '.join(opt)}" if opt else ""
        lines.append(f"    sub @LONG_VOWEL @CONSONANT{mid} uni05B0' by uni05B0.sheva_vocal;")
        lines.append(f"    sub uni05D5 uni05BC @CONSONANT{mid} uni05B0' by uni05B0.sheva_vocal;")
        lines.append(f"    sub uni05B4 uni05D9 @CONSONANT{mid} uni05B0' by uni05B0.sheva_vocal;")
    lines.extend(["  } heb_sheva_t2_after_long;", ""])

    lines.append("  lookup heb_sheva_t2_after_short_or_qamats {")
    lines.append("    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;")
    for opt in _OPT_PRE_VOWEL_MARKS:
        mid = f" {' '.join(opt)}" if opt else ""
        lines.append(f"    sub @SHORT_VOWEL @CONSONANT{mid} uni05B0' by uni05B0.sheva_silent;")
        lines.append(f"    sub @QAMATS_ALL @CONSONANT{mid} uni05B0' by uni05B0.sheva_silent;")
    lines.extend(["  } heb_sheva_t2_after_short_or_qamats;", ""])

    # 6. Tier 2D: Dagesh chazak (run before begadkefat so consonants are still base glyphs)
    lines.extend(
        [
            "  lookup heb_dagesh {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    sub @NON_BEGADKEFAT_CHAZAK uni05BC' by uni05BC.dagesh_chazak;",
            "    sub @NON_BEGADKEFAT_CHAZAK @SHIN_SIN_DOT uni05BC' by uni05BC.dagesh_chazak;",
            "    sub uni05D5 uni05BC' @ANY_VOWEL_OR_SHEVA_ALL by uni05BC.dagesh_chazak;",
            (
                "    sub @ANY_VOWEL_NO_SHEVA_ALL @BEGADKEFAT_6 uni05BC' "
                "@ANY_VOWEL_OR_SHEVA_ALL by uni05BC.dagesh_chazak;"
            ),
            (
                "    sub @ANY_VOWEL_NO_SHEVA_ALL uni05BD @BEGADKEFAT_6 uni05BC' "
                "@ANY_VOWEL_OR_SHEVA_ALL by uni05BC.dagesh_chazak;"
            ),
            (
                "    sub uni05D5 uni05BC @BEGADKEFAT_6 uni05BC' "
                "@ANY_VOWEL_OR_SHEVA_ALL by uni05BC.dagesh_chazak;"
            ),
            "  } heb_dagesh;",
            "",
        ]
    )

    # 7. Tier 2C: Begadkefat hard vs. soft
    lines.extend(
        [
            "  lookup heb_begadkefat_hard {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    sub uni05D1' @DAGESH_ALL by uni05D1.begadkefat_hard_b;",
            "    sub uni05DB' @DAGESH_ALL by uni05DB.begadkefat_hard_k;",
            "    sub uni05E4' @DAGESH_ALL by uni05E4.begadkefat_hard_p;",
            "  } heb_begadkefat_hard;",
            "",
            "  lookup heb_begadkefat_soft {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    sub uni05D1 by uni05D1.begadkefat_soft_v;",
            "    sub uni05DB by uni05DB.begadkefat_soft_kh;",
            "    sub uni05E4 by uni05E4.begadkefat_soft_f;",
            "  } heb_begadkefat_soft;",
            "",
        ]
    )

    # 8. Tier 2E: Shin vs. Sin dots
    lines.extend(
        [
            "  lookup heb_shin_sin {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    sub uni05C1 by uni05C1.shin_sh;",
            "    sub uni05C2 by uni05C2.sin_s;",
            "  } heb_shin_sin;",
            "",
        ]
    )

    # 9. Tier 2F: Furtive patah under word-final ח, ע, or הּ
    lines.extend(
        [
            "  lookup heb_furtive_patah {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    ignore sub @FURTIVE_GUTTURAL_BARE uni05B7' @WORD_CHAR_ALL;",
            "    ignore sub uni05D4 @DAGESH_ALL uni05B7' @WORD_CHAR_ALL;",
            "    sub @FURTIVE_GUTTURAL_BARE uni05B7' by uni05B7.furtive_patah;",
            "    sub uni05D4 @DAGESH_ALL uni05B7' by uni05B7.furtive_patah;",
            "  } heb_furtive_patah;",
            "",
        ]
    )

    # 10. Tier 2G: Quiescent alef & silent final he
    lines.extend(
        [
            "  lookup heb_quiescent_alef {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    ignore sub uni05D0' @ANY_VOWEL_OR_SHEVA_ALL;",
            "    ignore sub uni05D0' @DAGESH_ALL @ANY_VOWEL_OR_SHEVA_ALL;",
            "    sub uni05D0' by uni05D0.quiescent_alef;",
            "  } heb_quiescent_alef;",
            "",
            "  lookup heb_silent_final_he {",
            "    lookupflag UseMarkFilteringSet @HEB_NON_TEAMIM_MARKS;",
            "    ignore sub uni05D4' @WORD_CHAR_ALL;",
            "    sub uni05D4' by uni05D4.silent_final_he;",
            "  } heb_silent_final_he;",
            "} calt;",
            "",
        ]
    )

    return "\n".join(lines)


def compile_hebrew_fea(font: TTFont, rules: RuleSpec) -> str:
    """Compile generated Hebrew FEA into GSUB + GDEF MarkGlyphSetsDef, preserving GDEF classes."""
    orig_gdef = copy.deepcopy(font["GDEF"].table) if "GDEF" in font else None
    fea_source = generate_hebrew_fea(font, rules)
    addOpenTypeFeaturesFromString(font, fea_source, tables=["GSUB", "GDEF"])
    if orig_gdef is not None:
        gdef = font["GDEF"].table
        gdef.GlyphClassDef = orig_gdef.GlyphClassDef
        gdef.AttachList = orig_gdef.AttachList
        gdef.LigCaretList = orig_gdef.LigCaretList
        gdef.MarkAttachClassDef = orig_gdef.MarkAttachClassDef
    return fea_source

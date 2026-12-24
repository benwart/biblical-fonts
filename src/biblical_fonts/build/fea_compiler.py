"""Compile specs/latin/rules.yaml into OpenType FEA (ccmp + calt) and glyph specs."""

from __future__ import annotations

import unicodedata

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont

from biblical_fonts.build.colr_builder import CueGlyphSpec
from biblical_fonts.specs.schema import RuleSpec

_CLASS_ORDER = (
    "A_DIPH",
    "O_DIPH",
    "A_OR_O_DIPH",
    "E_NO_DIAERESIS",
    "I_UNACCENTED",
    "AE_LIG",
    "OE_LIG",
    "C",
    "G",
    "H",
    "N",
    "P",
    "S",
    "T",
    "X",
    "FRONT_VOWEL",
    "BACK_VOWEL",
    "VOWEL",
    "ACUTE_VOWEL",
    "TI_BLOCK_LEFT",
    "H_DIGRAPH_LEFT",
    "CONSONANT",
    "WORD_CHAR",
)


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


def collect_latin_glyph_specs(font: TTFont, rules: RuleSpec) -> list[CueGlyphSpec]:
    """Return every substituted glyph required by the Latin OpenType feature pipeline."""
    cmap = font.getBestCmap()

    def cls(name: str) -> list[str]:
        return _chars_to_glyphs(_expand_class_ordered(rules, name), cmap)

    specs: list[CueGlyphSpec] = []
    seen: set[str] = set()

    def add(base: str, target: str, cues: tuple[str, ...]) -> None:
        if target not in seen:
            specs.append(CueGlyphSpec(base_glyph=base, target_glyph=target, cues=cues))
            seen.add(target)

    # Exception targets
    for g in cls("H"):
        add(g, f"{g}.h_hard_k", ("h_hard_k",))
    for g in cls("T"):
        add(g, f"{g}.suppressed", ())

    # Multi-char palatals
    for g in cls("X"):
        add(g, f"{g}.xc_ksh", ("xc_ksh",))
    for g in cls("S"):
        add(g, f"{g}.sc_sh", ("sc_sh",))
    for g in cls("C"):
        add(g, f"{g}.cc_tch", ("cc_tch",))

    # Greek loans & gn
    for g in cls("C"):
        add(g, f"{g}.ch_k", ("ch_k",))
    for g in cls("P"):
        add(g, f"{g}.ph_f", ("ph_f",))
    for g in cls("T"):
        add(g, f"{g}.th_t", ("th_t",))
    for g in cls("G"):
        add(g, f"{g}.gn_ny", ("gn_ny",))

    # ti assibilation
    for g in cls("T"):
        add(g, f"{g}.ti_ts", ("ti_ts",))

    # Single palatals
    for g in cls("C"):
        add(g, f"{g}.c_ch", ("c_ch",))
    for g in cls("G"):
        add(g, f"{g}.g_j", ("g_j",))

    # Diphthongs
    for g in cls("AE_LIG"):
        add(g, f"{g}.ae_e", ("ae_e",))
    for g in cls("OE_LIG"):
        add(g, f"{g}.oe_e", ("oe_e",))
    for g in cls("A_DIPH"):
        add(g, f"{g}.ae_e", ("ae_e",))
    for g in cls("O_DIPH"):
        add(g, f"{g}.oe_e", ("oe_e",))

    # Silent h
    for g in cls("H"):
        add(g, f"{g}.h_silent", ("h_silent",))

    # Acute stress (single + dual with diphthong cues)
    acute_glyphs = cls("ACUTE_VOWEL")
    for g in acute_glyphs:
        add(g, f"{g}.acute_stress", ("acute_stress",))

    ae_diph_and_lig = set(cls("A_DIPH")) | set(cls("AE_LIG"))
    oe_diph_and_lig = set(cls("O_DIPH")) | set(cls("OE_LIG"))
    for g in acute_glyphs:
        if g in ae_diph_and_lig:
            add(g, f"{g}.ae_e.acute_stress", ("ae_e", "acute_stress"))
        if g in oe_diph_and_lig:
            add(g, f"{g}.oe_e.acute_stress", ("oe_e", "acute_stress"))

    return specs


def generate_latin_fea(font: TTFont, rules: RuleSpec) -> str:
    """Generate deterministic OpenType FEA source from specs/latin/rules.yaml."""
    cmap = font.getBestCmap()

    def cls(name: str) -> list[str]:
        return _chars_to_glyphs(_expand_class_ordered(rules, name), cmap)

    def suf(glyphs: list[str], suffix: str) -> list[str]:
        return [f"{g}.{suffix}" for g in glyphs]

    lines: list[str] = [
        "languagesystem DFLT dflt;",
        "languagesystem latn dflt;",
        "",
    ]

    # Spec classes
    for cls_name in _CLASS_ORDER:
        glyphs = cls(cls_name)
        if cls_name == "WORD_CHAR":
            # Include h.h_hard_k so word-boundary checks remain accurate after Lookup 1/2
            glyphs = [*glyphs, *suf(cls("H"), "h_hard_k")]
        lines.append(_fmt_class(cls_name, glyphs))

    # Plain-letter classes for exception matching
    lines.extend(
        [
            _fmt_class("I_PLAIN", _chars_to_glyphs(["i", "I"], cmap)),
            _fmt_class("L_PLAIN", _chars_to_glyphs(["l", "L"], cmap)),
            _fmt_class("M_PLAIN", _chars_to_glyphs(["m", "M"], cmap)),
            _fmt_class("O_PLAIN", _chars_to_glyphs(["o", "O"], cmap)),
            _fmt_class("U_PLAIN", _chars_to_glyphs(["u", "U"], cmap)),
            "",
            # Target substitution classes
            _fmt_class("H_HARD_K", suf(cls("H"), "h_hard_k")),
            _fmt_class("T_SUPPRESSED", suf(cls("T"), "suppressed")),
            _fmt_class("X_KSH", suf(cls("X"), "xc_ksh")),
            _fmt_class("S_SH", suf(cls("S"), "sc_sh")),
            _fmt_class("C_TCH", suf(cls("C"), "cc_tch")),
            _fmt_class("C_CH_K", suf(cls("C"), "ch_k")),
            _fmt_class("P_PH_F", suf(cls("P"), "ph_f")),
            _fmt_class("T_TH_T", suf(cls("T"), "th_t")),
            _fmt_class("G_GN_NY", suf(cls("G"), "gn_ny")),
            _fmt_class("T_TI_TS", suf(cls("T"), "ti_ts")),
            _fmt_class("C_CH", suf(cls("C"), "c_ch")),
            _fmt_class("G_J", suf(cls("G"), "g_j")),
            _fmt_class("AE_E", suf(cls("AE_LIG"), "ae_e")),
            _fmt_class("OE_E", suf(cls("OE_LIG"), "oe_e")),
            _fmt_class("A_AE_E", suf(cls("A_DIPH"), "ae_e")),
            _fmt_class("O_OE_E", suf(cls("O_DIPH"), "oe_e")),
            _fmt_class("H_SILENT", suf(cls("H"), "h_silent")),
            _fmt_class(
                "PALATAL_CLAIMED_PREFIX",
                [*suf(cls("X"), "xc_ksh"), *suf(cls("S"), "sc_sh"), *suf(cls("C"), "cc_tch")],
            ),
            _fmt_class(
                "H_DIGRAPH_CLAIMED",
                [*suf(cls("C"), "ch_k"), *suf(cls("P"), "ph_f"), *suf(cls("T"), "th_t")],
            ),
        ]
    )

    # Combined acute-stress source/target classes (plain acute + acute already carrying ae_e/oe_e)
    acute_src = cls("ACUTE_VOWEL")
    acute_dst = suf(acute_src, "acute_stress")
    ae_diph_and_lig = set(cls("A_DIPH")) | set(cls("AE_LIG"))
    oe_diph_and_lig = set(cls("O_DIPH")) | set(cls("OE_LIG"))
    for g in cls("ACUTE_VOWEL"):
        if g in ae_diph_and_lig:
            acute_src.append(f"{g}.ae_e")
            acute_dst.append(f"{g}.ae_e.acute_stress")
        if g in oe_diph_and_lig:
            acute_src.append(f"{g}.oe_e")
            acute_dst.append(f"{g}.oe_e.acute_stress")
    lines.append(_fmt_class("ACUTE_STRESS_SRC", acute_src))
    lines.append(_fmt_class("ACUTE_STRESS_DST", acute_dst))
    lines.append("")

    # Feature ccmp: canonical NFD -> NFC composition for all accented vowels in rules.yaml
    ccmp_rules: list[str] = []
    seen_ccmp: set[tuple[str, str]] = set()
    for ch in sorted(rules.expanded_classes["VOWEL"]):
        nfd = unicodedata.normalize("NFD", ch)
        if len(nfd) == 2 and ord(ch) in cmap:
            base_g = cmap.get(ord(nfd[0]))
            comb_g = cmap.get(ord(nfd[1]))
            if base_g and comb_g and (base_g, comb_g) not in seen_ccmp:
                seen_ccmp.add((base_g, comb_g))
                ccmp_rules.append(f"  sub {base_g} {comb_g} by {cmap[ord(ch)]};")

    lines.append("feature ccmp {")
    lines.extend(ccmp_rules)
    lines.append("} ccmp;")
    lines.append("")

    # Feature calt: ordered contextual lookups matching evaluator.py priority order
    lines.extend(
        [
            "feature calt {",
            "  lookup lat_exc_nihil {",
            "    ignore sub @WORD_CHAR @N @I_PLAIN @H' @I_PLAIN @L_PLAIN;",
            "    sub @N @I_PLAIN @H' @I_PLAIN @L_PLAIN by @H_HARD_K;",
            "  } lat_exc_nihil;",
            "",
            "  lookup lat_exc_mihi {",
            "    ignore sub @WORD_CHAR @M_PLAIN @I_PLAIN @H' @I_PLAIN;",
            "    ignore sub @M_PLAIN @I_PLAIN @H' @I_PLAIN @WORD_CHAR;",
            "    sub @M_PLAIN @I_PLAIN @H' @I_PLAIN by @H_HARD_K;",
            "  } lat_exc_mihi;",
            "",
            "  lookup lat_exc_totius {",
            "    ignore sub @WORD_CHAR @T @O_PLAIN @T' @I_UNACCENTED @U_PLAIN @S;",
            "    ignore sub @T @O_PLAIN @T' @I_UNACCENTED @U_PLAIN @S @WORD_CHAR;",
            "    sub @T @O_PLAIN @T' @I_UNACCENTED @U_PLAIN @S by @T_SUPPRESSED;",
            "  } lat_exc_totius;",
            "",
            "  lookup lat_palatals_multi {",
            "    sub @X' @C @FRONT_VOWEL by @X_KSH;",
            "    sub @X' @C @A_OR_O_DIPH @E_NO_DIAERESIS by @X_KSH;",
            "    sub @S' @C @FRONT_VOWEL by @S_SH;",
            "    sub @S' @C @A_OR_O_DIPH @E_NO_DIAERESIS by @S_SH;",
            "    sub @C' @C @FRONT_VOWEL by @C_TCH;",
            "    sub @C' @C @A_OR_O_DIPH @E_NO_DIAERESIS by @C_TCH;",
            "  } lat_palatals_multi;",
            "",
            "  lookup lat_greek_loans_and_gn {",
            "    sub @C' @H by @C_CH_K;",
            "    sub @P' @H by @P_PH_F;",
            "    sub @T' @H by @T_TH_T;",
            "    sub @G' @N by @G_GN_NY;",
            "  } lat_greek_loans_and_gn;",
            "",
            "  lookup lat_ti_assibilation {",
            "    ignore sub @TI_BLOCK_LEFT @T' @I_UNACCENTED @VOWEL;",
            "    sub @T' @I_UNACCENTED @VOWEL by @T_TI_TS;",
            "  } lat_ti_assibilation;",
            "",
            "  lookup lat_palatals_single {",
            "    ignore sub @PALATAL_CLAIMED_PREFIX @C';",
            "    sub @C' @FRONT_VOWEL by @C_CH;",
            "    sub @C' @A_OR_O_DIPH @E_NO_DIAERESIS by @C_CH;",
            "    sub @G' @FRONT_VOWEL by @G_J;",
            "    sub @G' @A_OR_O_DIPH @E_NO_DIAERESIS by @G_J;",
            "  } lat_palatals_single;",
            "",
            "  lookup lat_diphthongs {",
            "    sub @AE_LIG' by @AE_E;",
            "    sub @OE_LIG' by @OE_E;",
            "    sub @A_DIPH' @E_NO_DIAERESIS by @A_AE_E;",
            "    sub @O_DIPH' @E_NO_DIAERESIS by @O_OE_E;",
            "  } lat_diphthongs;",
            "",
            "  lookup lat_h_silent {",
            "    ignore sub @H_DIGRAPH_CLAIMED @H';",
            "    sub @H' by @H_SILENT;",
            "  } lat_h_silent;",
            "",
            "  lookup lat_acute_stress {",
            "    sub @ACUTE_STRESS_SRC by @ACUTE_STRESS_DST;",
            "  } lat_acute_stress;",
            "} calt;",
            "",
        ]
    )
    return "\n".join(lines)


def compile_latin_fea(font: TTFont, rules: RuleSpec) -> str:
    """Compile generated FEA into font GSUB table and return the FEA source."""
    fea_source = generate_latin_fea(font, rules)
    addOpenTypeFeaturesFromString(font, fea_source, tables=["GSUB"])
    return fea_source

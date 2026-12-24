# Latin Font Selection Spike

Evaluation of open-source base fonts, serif vs. sans-serif trade-offs, liturgical/Vulgate Unicode coverage, and OpenType `GSUB` open questions for [Biblical / Ecclesiastical Latin](../fonts/latin.md). For repo-wide licensing and shared `COLR`/pipeline decisions, see [Spikes Overview](index.md).

## Recommended Pick & Runner-Up

- **Recommended Pick: Source Serif 4** *(`adobe-fonts/source-serif`)* — Combines traditional Vulgate/book-serif readability (with unambiguous capital `I` vs. lowercase `l` distinction, vital in Latin words like *Ille*, *Israël*, *fílii*) with a generous x-height and sturdy strokes that balance compact SaySans-style `COLR` pronunciation hints cleanly on screen. Its `main` branch ships native **UFO** sources (`Roman/`, `Italic/`) plus modular `.fea` files (`familyGPOS.fea`, `features.fea`, `buildVFs.py`), enabling a clean `ufo2ft`/`fontmake` pipeline without proprietary format conversion, full coverage of Basic Latin, `æ`/`œ`, acute stress marks, diaereses, macrons, and combining marks with mature `GPOS` anchors, and active maintenance by Adobe. **License impact**: **SIL OFL 1.1** with Reserved Font Name `"Source"`—derivatives must remain under SIL OFL 1.1 and use an original family name (never containing `"Source"`).
- **Runner-Up: EB Garamond** *(`octaviopardo/EBGaramond12`)* — The premier open-source 16th-century Garamont revival, offering authentic liturgical/Vulgate book aesthetics, full Latin + macron + polytonic Greek coverage, active maintenance, and **no Reserved Font Name**. Ranked second only because its smaller x-height and finer Renaissance hairlines give less screen contrast next to micro-sized phonetic cues, and its primary editable sources are `.glyphs` (requiring `glyphsLib` export to UFO, though `sources/instance_ufos` is present).
- **Sans-Serif Alternative (if a SaySans-style sans base is preferred)**: **Source Sans 3** *(`adobe-fonts/source-sans`, UFO + `.fea`, OFL 1.1, RFN `"Source"`)* or **Noto Sans** *(`notofonts/latin-greek-cyrillic`, `.glyphspackage`, OFL 1.1, no RFN)*.

### Serif vs. Sans-Serif Trade-Off

- **Serif (`Source Serif 4`, `EB Garamond`, `Noto Serif`)**: Matches traditional Vulgate and liturgical editions, reduces eye fatigue over long biblical passages, and clearly separates capital `I` from lowercase `l` (*Ille*, *Israël*). Pairing a serif base with crisp **sans-serif** micro-hint glyphs in the `COLR` overlay creates natural visual separation between scripture text and phonetic cues.
- **Sans-Serif (`Source Sans 3`, `Noto Sans`, `Inter`)**: Mirrors [Say Sans](https://adam.am/saysans/) directly and maximizes legibility of dense phonetic cues at small UI sizes, at the cost of a less traditional liturgical feel and potential `I`/`l` confusion in neo-grotesques like Inter.

---

## Candidate Comparison Table

| Font | License (SPDX) | Reserved Font Name (RFN) | Editable Source Format | Target Script Coverage | Mark/Anchor Quality | Active Maintenance | Upstream Link |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Source Serif 4** *(Pick)* | `OFL-1.1` | `"Source"` | Native **UFO** (`Roman/`, `Italic/`) + modular `.fea` (`main` branch; binaries on `release`) | Complete: Basic Latin, `æ`/`œ`, acute stress (`á é í ó ú`), diaereses (`ë ï`), macrons (`ā ē ī ō ū`), combining marks (`U+0300–U+036F`) | Excellent: full `GPOS` `mark`/`mkmk` anchors in `familyGPOS.fea` | Active (pushed 2026-12-23) | [adobe-fonts/source-serif](https://github.com/adobe-fonts/source-serif) |
| **EB Garamond** *(Runner-Up)* | `OFL-1.1` | None | **Glyphs** (`EBGaramond.glyphs`, `EBGaramond-Italic.glyphs`) + `instance_ufos` + `config.yaml` | Complete: Basic Latin, `æ`/`œ`, acute, diaereses, macrons, combining marks (plus polytonic Greek) | Strong: full Latin/Greek `GPOS` mark anchors; smaller x-height leaves tighter vertical visual balance | Active (pushed 2026-03-27) | [octaviopardo/EBGaramond12](https://github.com/octaviopardo/EBGaramond12) |
| **Noto Serif** | `OFL-1.1` | None | **GlyphsPackage** (`NotoSerif.glyphspackage`, `NotoSerif-Italic.glyphspackage`) + `config-serif.yaml` | Complete: pan-Latin (all required precomposed + combining marks, macrons, liturgical accents) | Excellent: Google Fonts/Noto QA-verified `mark`/`mkmk` anchors | Very active (pushed 2026-12-17) | [notofonts/latin-greek-cyrillic](https://github.com/notofonts/latin-greek-cyrillic) |
| **Noto Sans** | `OFL-1.1` | None | **GlyphsPackage** (`NotoSans.glyphspackage`, `NotoSans-Italic.glyphspackage`) + `config-sans.yaml` | Complete: pan-Latin (all required precomposed + combining marks, macrons, liturgical accents) | Excellent: Google Fonts/Noto QA-verified `mark`/`mkmk` anchors | Very active (pushed 2026-12-17) | [notofonts/latin-greek-cyrillic](https://github.com/notofonts/latin-greek-cyrillic) |
| **Source Sans 3** | `OFL-1.1` | `"Source"` | Native **UFO** (`Upright/`, `Italic/`) + modular `.fea` (`main` branch) | Complete: Basic Latin, `æ`/`œ`, acute, diaereses, macrons, combining marks | Excellent: full `GPOS` `mark`/`mkmk` anchors; crisp `I`/`l` differentiation for a humanist sans | Active (pushed 2026-12-15) | [adobe-fonts/source-sans](https://github.com/adobe-fonts/source-sans) |
| **Libertinus Serif** | `OFL-1.1` | `"Linux Libertine"`, `"Biolinum"`, `"STIX Fonts"` *(not `"Libertinus"`)* | **FontForge SFD** (`sources/LibertinusSerif-*.sfd`; built with Fontship) | Complete: Basic Latin, `æ`/`œ`, acute, diaereses, macrons, combining marks (plus polytonic Greek, IPA) | Good: extensive marks, though SFD workflow is less ergonomic for modern `fontmake`/`ufo2ft` pipelines | Moderate (pushed 2024-10-02) | [alerque/libertinus](https://github.com/alerque/libertinus) |
| **Crimson Pro** | `OFL-1.1` | None | **Glyphs** (`CrimsonPro.glyphs`, `CrimsonPro-Italic.glyphs`) + `config.yaml` | Complete: Basic Latin, `æ`/`œ`, acute, diaereses, macrons, combining marks | Good: solid Latin-Extended `GPOS` anchors; book-oriented serif proportions | Active (pushed 2026-10-08) | [Fonthausen/CrimsonPro](https://github.com/Fonthausen/CrimsonPro) |
| **Inter** | `OFL-1.1` | None | **GlyphsPackage** (`src/Inter-Roman.glyphspackage`, `Inter-Italic.glyphspackage`) + `src/features/` | Complete: Basic Latin, `æ`/`œ`, acute, diaereses, macrons, combining marks | Strong: modern UI-tuned anchors; neo-grotesque `I`/`l` ambiguity unless `cv05`/`ss02` enabled | Moderate (pushed 2024-11-19) | [rsms/inter](https://github.com/rsms/inter) |
| **Roboto v3 Classic** | `OFL-1.1` | None | Native **UFO** (`sources/Roboto-*.ufo`) + `Roboto.designspace` | Complete: Basic Latin, `æ`/`œ`, acute, diaereses, macrons, combining marks | Strong: Google Fonts QA-verified `GPOS` anchors | Active (pushed 2026-06-17) | [googlefonts/roboto-3-classic](https://github.com/googlefonts/roboto-3-classic) |
| **Roboto v2 (Legacy)** *(Apache-2.0 check)* | `Apache-2.0` | None | Legacy UFO masters (`src/`) | Complete for core Latin, but outdated hinting/metrics vs. v3 | Older anchor/build stack; superseded by OFL-1.1 v3 | **Archived** (read-only 2025-04-01) | [googlefonts/roboto-2](https://github.com/googlefonts/roboto-2) |

---

## Excluded / Incompatible Notable Fonts

- **Roboto v2** (`googlefonts/roboto-2`, `Apache-2.0`): Archived and unmaintained as of 2025-04-01; upstream Google Fonts migrated active Roboto (`roboto-3-classic`), Tinos (`googlefonts/tinos`), Arimo, Open Sans, and Noto to **SIL OFL 1.1**.
- **Google Fonts `apache/` directory** (`google/fonts/tree/main/apache`): Contains no modern book-text Latin serif or humanist sans family suitable for biblical reading (only novelty/display/handwriting fonts, legacy `robotoslab`, `opensanshebrew`, `kosugi`, and `jsmath*`).
- **GNU FreeFont / Computer Modern Unicode** (`GPL-3.0-or-later WITH Font-exception-2.0`): Excluded in favor of OFL 1.1 due to heavier copyleft source-offer compliance for downstream distributors and ambiguity around subsetted/modified font binaries under the FSF Font Exception.
- **Proprietary liturgical / scholarly serifs** (Adobe Garamond Pro, Minion Pro, Brill): Non-open licenses forbidding open-source modification and redistribution.

---

## Canonical Vulgate & Liturgical Test Passages

### Passage 1 — Vulgate John 1:1–5 (Liturgical Accents, Palatal `c`, `nihil`, `ae`/`æ`, Silent `h`)

> In princípio erat Verbum, et Verbum erat apud Deum, et Deus erat Verbum. Hoc erat in princípio apud Deum. Ómnia per ipsum facta sunt: et sine ipso factum est **nihil**, quod factum est. In ipso vita erat, et vita erat lux **hóminum**: et lux in **ténebris** lucet, et **ténebræ** eam non comprehendérunt.

- **Palatal vs. hard `c`**: `c` + `i` (`/tʃ/` in *princípio*) and `c` + `e` (`/tʃ/` in *lucet*) vs. hard `c` (*Hoc*, *facta*).
- **Ecclesiastical `nihil` vs. silent `h`**: `nihil` (`h` -> `/k/`) vs. silent `h` (*Hoc*, *hóminum*, *comprehendérunt*).
- **Ligatures & accents**: Precomposed `æ` (`U+00E6` in *ténebræ*) and liturgical acute stress accents (`í`, `ó`, `é`).

### Passage 2 — Liturgical Composite (Luke 1:28, Gloria, Agnus Dei & Psalm 121:4)

> Ave, **grátia** plena, Dóminus tecum. Glória in **excélsis** Deo, et in terra pax homínibus bonæ voluntátis. **Agnus** Dei, qui tollis **peccáta** mundi, miserére nobis. Ecce non dormitábit neque dórmiet, qui custódit **Israël**. **Descéndit** de **cælis**; **regína** **cœli**, lætáre; **mihi** autem adhærere Deo bonum est.

- **`ti` + vowel**: `/tsi/` in *grátia*.
- **`gn` vs. `g` + front vowel**: `gn` -> `/ɲ/` (*Agnus*) vs. `g` + `i` -> `/dʒ/` (*regína*).
- **`sc`/`xc` + front vowel**: `sc` + `e` -> `/ʃ/` (*Descéndit*) and `xc` + `e` -> `/kʃ/` (*excélsis*).
- **Geminate `cc` + front vs. back vowel**: `cc` + `e` -> `/ttʃ/` (*Ecce*) vs. hard `cc` + `a` (*peccáta*).
- **Digraphs, ligatures, diaeresis & `mihi`**: `æ`/`ae` (*bonæ*, *cælis*, *lætáre*, *adhærere*) and `œ`/`oe` (*cœli*) -> `/e/`; diaeresis breaking diphthong (*Israël*, `ë` = `U+00EB`); `mihi` (`h` -> `/k/`).

### Passage 3 — `ti` Exceptions, Greek Loans (`ch`/`ph`/`th`) & Pedagogical Macrons

> Amen, amen dico vobis: qui non intrat per **óstium** in ovíle óvium, fur est et latro. Coram **totíus** pópuli **iustítia** et **quæstióne**; **Míchaël** archángelus, **prophéta** et **thrónus**.
>
> *(Macronized pedagogical line)*: In **prīncipiō** **creāvit** Deus **caelum** et terram.

- **`ti` + vowel exceptions**: `ti` stays `/ti/` when preceded by `s` (*óstium*, *quæstióne*, and contrast *iustítia* where the first `ti` follows `s` -> `/sti/` and the second `ti` -> `/tsi/`) or when accented (`í` in *totíus*).
- **Greek digraph loans**: `ch` -> `/k/` (*Míchaël*, *archángelus*), `ph` -> `/f/` (*prophéta*), `th` -> `/t/` (*thrónus*), plus diaeresis (`ë` in *Míchaël*).
- **Pedagogical macrons**: Latin Extended-A macrons (`ā ē ī ō ū`, `U+0101–U+016B`) for Classical/pedagogical texts.

---

## Latin Open Questions

| Question | Why It Matters | Proposed Default | Needs Human Decision? |
| :--- | :--- | :--- | :--- |
| **1. Serif vs. Sans-Serif base aesthetic** | Serif (`Source Serif 4`) fits traditional Vulgate reading and keeps `I`/`l` unambiguous; sans (`Source Sans 3`) mirrors SaySans closely. | **Source Serif 4** base with crisp sans-serif micro-hint glyphs in `COLR`. | **Yes** (aesthetic preference) |
| **2. `ti` + vowel exception handling in pure `GSUB`** | Standard rule (`ti` + vowel -> `/tsi/` unless preceded by `s`, `t`, `x`) works cleanly in `GSUB`, and accented `tí` (*totíus*) is catchable via codepoint `í`, but unaccented *totius* or Greek loans (*Miltiades*) cannot be distinguished without a word-exception trie. | Implement core `s`/`t`/`x` + accented `í` exclusions in `GSUB`, plus a tiny bounded SaySans-style exception list for high-frequency Vulgate words (*totius*). | No |
| **3. `mihi` / `nihil` (`h` -> `/k/`) contextual rule** | Ecclesiastical tradition pronounces `h` as `/k/` specifically in *mihi* and *nihil* (and compounds like *nihilum*), while `h` is silent everywhere else. | Include exact case-insensitive `GSUB` contextual chains for `mihi` and `nihil` (and `nihil-` stems); mute all other `h` (except `ch`/`ph`/`th`). | No |
| **4. Stress cues on unaccented Vulgate text** | Liturgical editions include acute accents (`á é í ó ú`), which `GSUB` can highlight directly. Raw unaccented Vulgate text cannot have penultimate vs. antepenultimate stress deduced in pure `GSUB` without vowel-length/lexicon data. | Highlight acute stress marks when present in input text; do **not** attempt heuristic stress guessing on unaccented Latin. | No |
| **5. Restored Classical (`ss01`) phasing** | Maintaining two full rule sets (Ecclesiastical + Classical `ss01`) doubles early FEA/test surface in Phase 2. | Ship **Ecclesiastical** as default in Phase 2; add Restored Classical (`ss01`) in Phase 3/4. | No |
| **6. Digraphs (`ae`/`oe`) vs. ligatures (`æ`/`œ`) & diaeresis (`aë`/`oë`)** | Vulgate editions vary between `caelum`/`cælum` and `coeli`/`cœli`; diaeresis (`Israël`, `aër`) must suppress the `/e/` merge. | Support both `ae`/`oe` digraphs and `æ`/`œ` ligatures identically in `GSUB`, with negative lookahead/context excluding `ë`/`ï` (`U+00EB`/`U+00EF`) and combining diaeresis (`U+0308`). | No |

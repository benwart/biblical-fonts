# Architecture & Roadmap

This page outlines the technical architecture for building the three pronunciation fonts and the phased roadmap from specification to release.

## Why Three Separate Fonts?

Rather than bundling Greek, Hebrew, and Latin into a single pan-script font, each language is built and distributed as its own font family:

- **Shaping isolation**: Hebrew requires right-to-left (RTL) OpenType layout and heavy combining-mark positioning (*niqqud* + *te'amim*), whereas Greek and Latin are left-to-right (LTR) with distinct contextual substitution rules.
- **Compact file size**: Keeping glyph sets and `COLR`/`CPAL` hint layers per-language produces small `.ttf` and `.woff2` files suitable for web embedding.
- **Independent cadence**: Each font can mature, be tested against its own biblical corpus, and release independently without blocking the other languages.

## Approved Starter Base Fonts

Initial builds target one approved SIL OFL 1.1 starter base font per script (additional base fonts can be added later), each providing editable `.ufo` or `.glyphs` sources:

| Language | Lectio Family Name | Approved Starter Base Font | Upstream | License & RFN | Source Format |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Biblical Greek (Koine)** | **Lectio Greek** | **Gentium v7** | SIL Global | `SIL OFL 1.1` (RFNs: `"Gentium"`, `"SIL"`) | Native UFO3 + `.designspace` + `.feax` |
| **Biblical Hebrew** | **Lectio Hebrew** | **Noto Serif Hebrew** | `notofonts/hebrew` | `SIL OFL 1.1` (No RFN) | `.glyphs` |
| **Biblical / Ecclesiastical Latin** | **Lectio Latin** | **Source Serif 4** | Adobe | `SIL OFL 1.1` (RFN: `"Source"`) | Native UFO + modular `.fea` |

All three released families use original **Lectio** family names (`Lectio Greek`, `Lectio Hebrew`, `Lectio Latin`), avoiding every upstream Reserved Font Name (`"Gentium"`, `"SIL"`, `"Source"`). See [Logo & Brand](logo.md) for brand marks and palette tokens.

## Font-Building Pipeline

Inspired by [Say Sans](https://adam.am/saysans/), all pronunciation logic lives inside standard OpenType tables so the fonts work natively in browsers and desktop applications without external runtimes. Editable `.ufo`/`.glyphs` sources compile via `fontmake`/`ufo2ft`, followed by `fontTools` post-processing to inject `COLR` v0/`CPAL` color tables and vertical metrics:

```mermaid
flowchart TD
    A["Base Glyph Sources (.ufo / .glyphs)"] --> D["OpenType Feature Compiler (fontmake / ufo2ft + FEA)"]
    B["Pronunciation Rule Specs (Contextual Digraphs, Marks, Exceptions)"] --> D
    C["Hint Glyph Library (Compact Phonetic Marks & Color Layers)"] --> D
    D --> E["GSUB Contextual Substitutions & GPOS Mark Positioning"]
    E --> F["fontTools Post-Processing (COLR v0 / CPAL Light & Dark Palettes)"]
    F --> G["Optional Variable Axis (Hint Level / Visibility)"]
    G --> H["Build Artifacts (.ttf & .woff2)"]
    H --> I["Corpus Verification & Visual Regression Tests"]
```

### Core Technical Components

1. **OpenType `GSUB` (Contextual Substitutions)**:
   - Maps character sequences (digraphs, vowel combinations, positional forms, silent letters) to annotated glyphs or multi-glyph hint overlays purely within the shaping engine (HarfBuzz, CoreText, DirectWrite).
   - Supports optional **Stylistic Sets** (`ss01`, `ss02`) for alternate pronunciation traditions (e.g., Erasmian vs. Reconstructed Koine in Greek, Ecclesiastical vs. Classical in Latin).
2. **OpenType `GPOS` (Mark Positioning)**:
   - Aligns pronunciation hints cleanly above or below base glyphs while avoiding collisions with Greek polytonic accents/breathings and Hebrew *niqqud*/*te'amim*.
   - Preserves advance widths so enabling or dimming hints does not shift line wrapping.
3. **`COLR` v0 / `CPAL` Color Palettes**:
   - Uses layered color glyphs (`COLR` v0 + `CPAL` injected via `fontTools`) so base letters remain in the foreground text color while pronunciation hints use a secondary accent color and silent letters use a muted tone.
   - Ships both **light** and **dark** `CPAL` palettes (`font-palette` / `@font-palette-values` on the web) so hints stay legible in both themes.
4. **Optional Variable Axis (Stretch Goal)**:
   - Following Say Sans's "Help" slider concept, an OpenType variation axis can let readers smoothly scale down or hide pronunciation cues as their fluency grows.

## Roadmap & Milestones

| Phase | Milestone | Scope & Exit Criteria |
| :--- | :--- | :--- |
| **Phase 0** | **Documentation & Specification** *(Complete)* | Zensical documentation site live on GitHub Pages; scope, pronunciation targets, and architecture defined for all three languages. |
| **Phase 1** | **Pronunciation Rule Specs & Test Corpora** *(Complete)* | Machine-readable YAML rule specs (`specs/{greek,hebrew,latin}/rules.yaml`), representative biblical test corpora (`corpus.yaml`), pure-Python schema validator and reference evaluator (`src/biblical_fonts/specs/`), and full automated `pytest` suite. See [Pronunciation Rule Specs](specs.md). |
| **Phase 2** | **OpenType Prototypes (Latin, Greek & Hebrew)** *(Complete)* | End-to-end build pipelines (`src/biblical_fonts/build/`) compiling `specs/{latin,greek,hebrew}/rules.yaml` over pinned Source Serif 4 `4.005R`, Gentium `v7.000`, and Noto Serif Hebrew `v2.004` via `fontTools` + `feaLib` into `Lectio{Latin,Greek,Hebrew}-Regular.ttf` and `.woff2` with `ccmp`/`calt`, `GPOS` mark positioning, `COLR` v0/`CPAL` v1 (Dark/Light/Hints-Off palettes), full `uharfbuzz` shaping verification (`tests/test_{latin,greek,hebrew}_font.py`), and live interactive web specimens across [Biblical / Ecclesiastical Latin](fonts/latin.md), [Biblical Greek (Koine)](fonts/greek.md), [Biblical Hebrew](fonts/hebrew.md), and the home-page showcase. |
| **Phase 3** | **Expand to All Three Languages** | Implement contextual rule engines and glyph hint layers for Biblical Greek, Biblical Hebrew (RTL), and Ecclesiastical Latin. |
| **Phase 4** | **Cross-Platform Testing & Interactive Specimen** | Automated shaping verification (HarfBuzz) and visual checks across Chrome, Safari, Firefox, and macOS/Windows desktop apps, plus interactive web specimens in the docs. |
| **Phase 5** | **Packaging & Open Release** | Versioned `.ttf` / `.woff2` release bundles under **SIL OFL 1.1** (`LICENSE-OFL.txt`, with upstream copyright notices and `OFL.txt` bundled per font release and original family names avoiding upstream RFNs), while code, build scripts, FEA generators, tests, and documentation remain **MIT** (`LICENSE`), alongside installation and `@font-face` guides. |

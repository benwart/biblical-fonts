# Architecture & Roadmap

This page outlines the technical architecture for building the three pronunciation fonts and the phased roadmap from specification to release.

## Why Three Separate Fonts?

Rather than bundling Greek, Hebrew, and Latin into a single pan-script font, each language is built and distributed as its own font family:

- **Shaping isolation**: Hebrew requires right-to-left (RTL) OpenType layout and heavy combining-mark positioning (*niqqud* + *te'amim*), whereas Greek and Latin are left-to-right (LTR) with distinct contextual substitution rules.
- **Compact file size**: Keeping glyph sets and `COLR`/`CPAL` hint layers per-language produces small `.ttf` and `.woff2` files suitable for web embedding.
- **Independent cadence**: Each font can mature, be tested against its own biblical corpus, and release independently without blocking the other languages.

## Font-Building Pipeline

Inspired by [Say Sans](https://adam.am/saysans/), all pronunciation logic lives inside standard OpenType tables so the fonts work natively in browsers and desktop applications without external runtimes:

```mermaid
flowchart TD
    A["Base Glyph Sources (UFO / Glyphs)"] --> D["OpenType Feature Compiler (FEA / fontTools)"]
    B["Pronunciation Rule Specs (Contextual Digraphs, Marks, Exceptions)"] --> D
    C["Hint Glyph Library (Compact Phonetic Marks & Color Layers)"] --> D
    D --> E["GSUB Contextual Substitutions & GPOS Mark Positioning"]
    E --> F["COLR / CPAL Color Tables (Light & Dark Palettes)"]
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
3. **`COLR` / `CPAL` Color Palettes**:
   - Uses layered color glyphs so base letters remain in the foreground text color while pronunciation hints use a secondary accent color and silent letters use a muted tone.
   - Ships both **light** and **dark** `CPAL` palettes (`font-palette` / `@font-palette-values` on the web) so hints stay legible in both themes.
4. **Optional Variable Axis (Stretch Goal)**:
   - Following Say Sans's "Help" slider concept, an OpenType variation axis can let readers smoothly scale down or hide pronunciation cues as their fluency grows.

## Roadmap & Milestones

| Phase | Milestone | Scope & Exit Criteria |
| :--- | :--- | :--- |
| **Phase 0** | **Documentation & Specification** | Zensical documentation site live on GitHub Pages; scope, pronunciation targets, and architecture defined for all three languages. |
| **Phase 1** | **Pronunciation Rule Specs & Test Corpora** | Machine-readable rule tables and representative biblical test passages (NT Greek, Masoretic Hebrew, Vulgate Latin) covering edge cases. |
| **Phase 2** | **OpenType Prototype (First Font)** | End-to-end build script (`fontTools` + FEA) producing a working `.ttf` and `.woff2` with `GSUB`, `GPOS`, and `COLR`/`CPAL` light/dark palettes. |
| **Phase 3** | **Expand to All Three Languages** | Implement contextual rule engines and glyph hint layers for Biblical Greek, Biblical Hebrew (RTL), and Ecclesiastical Latin. |
| **Phase 4** | **Cross-Platform Testing & Interactive Specimen** | Automated shaping verification (HarfBuzz) and visual checks across Chrome, Safari, Firefox, and macOS/Windows desktop apps, plus interactive web specimens in the docs. |
| **Phase 5** | **Packaging & Open Release** | Versioned `.ttf` / `.woff2` release bundles under an open font license (SIL OFL) with installation and `@font-face` guides. |

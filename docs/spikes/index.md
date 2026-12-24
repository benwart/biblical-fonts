# Font Selection & Architecture Spikes

This section summarizes the Round 1 base-font selection spikes for **Biblical Greek (Koine)**, **Biblical Hebrew**, and **Biblical / Ecclesiastical Latin**, reconciles their licensing findings into a repository-wide **License Strategy & Recommendation**, and captures the **Cross-Cutting Architecture Open Questions** to close before Phase 2 implementation.

!!! note "Preview & Repository Policy"
    These spikes use structured comparison tables, canonical Unicode test passages, and primary upstream links. No candidate `.ttf`/`.woff2` binaries are vendored yet, and no third-party font CDNs are loaded—preserving the project's local-only, zero-network-call stance.

## Executive Summary: Starter Picks & Runner-Ups

All three spikes independently verified primary upstream repositories and reached the same licensing conclusion: **no production-grade MIT or Apache 2.0 base font exists for Biblical Greek, Biblical Hebrew, or modern book-text Biblical Latin**. Every viable, actively maintained candidate across all three scripts is licensed under **SIL OFL 1.1**.

| Language | Recommended Starter Pick | Runner-Up | Starter License & RFN | Starter Source Format | Spike Details |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Biblical Greek (Koine)** | **Gentium** *(v7.000, SIL Global)* | **Noto Serif / Noto Sans** *(v2.015)* | `OFL-1.1` (RFNs: `"Gentium"`, `"SIL"`) | Native UFO3 + `.designspace` + `.feax` | [Greek Font Selection](greek.md) |
| **Biblical Hebrew** | **Noto Serif Hebrew** *(notofonts/hebrew)* | **Ezra SIL** *(v2.51, OFL)* / **Taamey D** *(GPLv2+FE QA oracle)* | `OFL-1.1` (No RFN) | `.glyphs` (`fontmake`/`ufo2ft`) | [Hebrew Font Selection](hebrew.md) |
| **Biblical / Ecclesiastical Latin** | **Source Serif 4** *(Adobe)* | **EB Garamond** *(octaviopardo)* / **Source Sans 3** *(sans alt)* | `OFL-1.1` (RFN: `"Source"`) | Native UFO + modular `.fea` | [Latin Font Selection](latin.md) |

### Cross-Spike Reconciliation

- **Unified build toolchain**: All three starter picks provide modern editable sources (`.ufo` or `.glyphs`) with mature `GPOS` `mark`/`mkmk` anchors that compile reproducibly with `fontmake`/`ufo2ft`, followed by `fontTools` post-processing for `COLR` v0 + `CPAL` layers.
- **Unified font license**: All three starter picks (and all OFL runner-ups) require derivative fonts to be distributed under **SIL OFL 1.1**, and two picks (`Gentium` and `Source Serif 4`) carry Reserved Font Names that our derived families must not reuse.

---

## License Strategy & Recommendation

### Adopted Repository License Strategy

!!! success "Approved Decisions"
    - **Starter Base Fonts**: **Gentium v7** (Biblical Greek), **Noto Serif Hebrew** (Biblical Hebrew), and **Source Serif 4** (Biblical / Ecclesiastical Latin). Additional base fonts may be added later.
    - **Dual-License Strategy**: **MIT** (`LICENSE`) for code, build scripts, FEA generators, tests, and documentation; **SIL OFL 1.1** (`LICENSE-OFL.txt`) for all font sources and compiled `.ttf`/`.woff2` binaries, with upstream copyright notices and `OFL.txt` bundled per font release and original family names avoiding upstream RFNs.

### Evaluation of Repository License Paths

| Path | Viability Across Greek / Hebrew / Latin | Legal & Maintenance Impact | Verdict |
| :--- | :--- | :--- | :--- |
| **(a) Dual-License: MIT (code, build scripts, FEA generators, docs) + SIL OFL 1.1 (font sources & compiled `.ttf`/`.woff2`)** | **100% viable across all three scripts.** Every top modern candidate in Greek, Hebrew, and Latin is `OFL-1.1`. | Legally clean and industry-standard for open font repositories. Tooling and docs stay maximally permissive (MIT), while font sources and binaries satisfy upstream OFL 1.1 terms. | **Recommended Default** |
| **(b) Apache 2.0 fonts + MIT/Apache code** | **Not viable.** Verified live: Google Fonts migrated Noto, Roboto (`roboto-3-classic`), Tinos, Arimo, and Open Sans from Apache 2.0 to **SIL OFL 1.1**. Archived `roboto-2` (Apache 2.0) lacks full polytonic Greek, and `google/fonts/apache/` has no modern book-text Latin serif or Masoretic Hebrew (*te'amim*) fonts. | Forces unmaintained legacy forks or dropping Greek/Hebrew base-font quality. | **Reject** |
| **(c) Pure MIT (entire repo including fonts)** | **Legally impossible** if deriving from any SIL OFL 1.1 base font. | OFL 1.1 Condition 5 forbids relicensing modified font software under MIT. Only possible if drawing all glyphs for all three scripts from scratch. | **Reject** |

### Key Legal Mechanics

1. **MIT vs. SIL OFL 1.1 Compatibility**:
   - Modified SIL OFL 1.1 font software **cannot** be relicensed under MIT (OFL 1.1 Condition 5 requires derivatives to remain wholly under SIL OFL 1.1).
   - A repository **can** host MIT-licensed build code, Python/FEA generators, tests, and documentation alongside SIL OFL 1.1 font sources and compiled binaries, provided the license boundary is explicitly documented and `OFL.txt` travels with every font source and binary distribution.
2. **OFL 1.1 Derivative & No-Standalone-Sale Rules**:
   - **Derivatives**: Must remain under SIL OFL 1.1 and preserve upstream copyright notices and `OFL.txt`.
   - **No standalone sale (Condition 1)**: Neither the original nor modified font software may be sold *by itself*. Fonts **may** be bundled, embedded in documents, websites, or apps, or shipped inside commercial software without applying copyleft to the surrounding application or document.
3. **Reserved Font Names (RFN — Condition 3)**:
   - Modified versions must **never** use an upstream Reserved Font Name in their font names (`name` table IDs 1, 4, 6, 16)—specifically `"Gentium"` / `"SIL"` (Gentium), `"Source"` (Source Serif 4 / Source Sans 3), or `"Linux Libertine"` / `"Biolinum"` / `"STIX Fonts"` (Libertinus).
   - All three released fonts must use original family names (for example, *Verbum Greek*, *Verbum Hebrew*, *Verbum Latin*, or another chosen project brand).
4. **Why GPL + Font Exception (GPL+FE) Is Less Ergonomic Than SIL OFL 1.1**:
   - GPL+FE is a software copyleft license with an embedding exception for *unaltered portions* embedded in documents.
   - Downstream web and app packagers who subset, convert, or modify fonts face stricter GPL source-offer obligations and ambiguity over whether subsetted web fonts remain "unaltered portions." SIL OFL 1.1 is purpose-built for typography, permits web/document embedding without software-copyleft friction, and is the universal standard across SIL, Adobe Fonts, and Google Fonts.

### Recommended File Layout (Dual MIT + SIL OFL 1.1)

```text
/
├── LICENSE                  # MIT — covers build scripts, Python/FEA generators, tests, docs
├── LICENSE-OFL.txt          # SIL OFL 1.1 — covers all font sources and compiled .ttf/.woff2 binaries
├── README.md                # Explicit "Licensing" table mapping paths -> MIT vs. SIL OFL 1.1
├── docs/architecture.md     # Update Phase 5 to document MIT (code/docs) + SIL OFL 1.1 (fonts)
└── fonts/
    ├── greek/OFL.txt        # Bundled in Greek release archive with upstream attribution
    ├── hebrew/OFL.txt       # Bundled in Hebrew release archive with upstream attribution
    └── latin/OFL.txt        # Bundled in Latin release archive with upstream attribution
```

---

## Cross-Cutting Architecture Open Questions

| Question | Why It Matters | Proposed Default | Needs Human Decision? |
| :--- | :--- | :--- | :--- |
| **1. `COLR` v0 vs. `COLR` v1 + `CPAL` (light/dark palettes)** | `COLR` v0 + `CPAL` has full native support across Chrome, Firefox, Safari/CoreText, Windows DirectWrite, and HarfBuzz, plus CSS `font-palette` / `@font-palette-values` for light and dark themes. `COLR` v1 (gradients/paint graphs) lacks native Safari/CoreText support and adds complexity unnecessary for flat phonetic cues. | **Standardize on `COLR` v0 + `CPAL`** (shipping both light and dark palettes) as the Phase 2 baseline. | No |
| **2. SaySans-style glyph-overlay + `GPOS` vs. HTML `<ruby>` / interlinear** | HTML `<ruby>` requires custom markup and breaks in plain-text editors, PDFs, e-readers, and mobile apps. `GSUB` overlay/multi-glyph substitution + `GPOS` mark positioning keeps plain Unicode input untouched, preserves advance widths (zero line-wrap shift when toggling hints), and places cues in dedicated vertical clearance. | **SaySans-style `GSUB` + `GPOS` overlay** inside the font; never require `<ruby>` markup. | No |
| **3. Vertical metrics headroom (`ascender`/`descender`/`typoAscender`/`winAscent`)** | Stacked phonetic cues above Greek breathings/accents or Hebrew *niqqud*/*te'amim* will clip in browsers and desktop apps unless `OS/2` and `hhea` vertical metrics reserve explicit headroom. | Expand `OS/2.sTypoAscender`/`sTypoDescender`, `hhea.ascender`/`descender`, and `OS/2.usWinAscent`/`usWinDescent` uniformly across the hint clearance zone, and set `OS/2.fsSelection` bit 7 (`USE_TYPO_METRICS`) for consistent cross-OS line height (~1.35–1.5 em). | No |
| **4. Build pipeline: editable sources (`fontmake`/`ufo2ft`) vs. patching compiled `.ttf` (`fontTools`)** | Patching a compiled `.ttf` works for trivial metadata tweaks, but adding complex contextual `GSUB`, non-colliding `GPOS` mark anchors, and optional variable axes is brittle against pre-compiled binary tables. Editable sources (`.ufo`/`.glyphs`) with upstream `GPOS` anchors let `fontmake`/`ufo2ft` compile clean OpenType tables reproducibly. | **Hybrid pipeline**: build base + `GSUB`/`GPOS` from editable sources (`.ufo`/`.glyphs` + `.fea`) via `fontmake`/`ufo2ft`, then use **`fontTools`** post-build scripts to inject `COLR` v0 / `CPAL` tables, set vertical metrics, and emit `.ttf` + `.woff2`. | No |
| **5. Hint-level toggle (`CPAL` transparent palette vs. Stylistic Set vs. Variable `HELP` axis)** | Readers need a way to dim or hide hints as fluency grows. A `CPAL` transparent palette (via CSS `font-palette`) is tiny and instant in browsers; an OpenType stylistic set (`ss0x`) works in desktop apps without CSS; a Variable Font `HELP` axis (SaySans-style slider) enables continuous fading/scaling but multiplies master/delta complexity. | **Phase 2**: ship light, dark, and transparent/muted `CPAL` palettes + a discrete stylistic set (`ss0x`) for app-level hint-off / tradition switching. **Phase 4 stretch**: evaluate a Variable Font `HELP` axis once static/color shaping is proven. | **Yes** (confirm Phase 4 priority for `HELP` axis) |
| **6. Repo dual-license adoption (MIT + SIL OFL 1.1)** | Root `LICENSE` is MIT while all viable base fonts are SIL OFL 1.1; required a clear boundary before vendoring font sources or cutting Phase 2 builds. | Adopted **MIT (code/tooling/docs) + SIL OFL 1.1 (fonts)** via `LICENSE`, `LICENSE-OFL.txt`, and the `README.md` license table. | **Resolved** (Approved) |

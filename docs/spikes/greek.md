# Greek Font Selection Spike

Evaluation of open-source base fonts, polytonic Unicode coverage, vertical mark clearance, and OpenType `GSUB`/`GPOS` open questions for [Biblical Greek (Koine)](../fonts/greek.md). For repo-wide licensing and shared `COLR`/pipeline decisions, see [Spikes Overview](index.md).

## Recommended Pick & Runner-Up

- **Recommended Pick: Gentium** *(formerly Gentium Plus, SIL Global, v7.000, `silnrsi/font-gentium`)* — Purpose-built by SIL for polytonic Greek and multi-tier diacritic stacking, Gentium ships native **UFO3 + `.designspace` + `.feax`** sources (`source/masters/Gentium-*.ufo`, `source/opentype/grk_compose.feax`, `gpos.feax`, `gsub.feax`) that integrate cleanly into a `fontTools`/`ufo2ft` build pipeline. Its generous vertical headroom (`unitsPerEm = 2048`, `xHeight = 930`, `ascender = 1940`, `winAscent = 2600`, `winDescent = 1445`) keeps pronunciation cues above or below stacked polytonic marks from clipping. Actively maintained (v7.000 released June 2025; commits through December 2026) and already familiar to Biblical Greek readers. **License impact**: SIL OFL 1.1 with Reserved Font Names `"Gentium"` and `"SIL"`—our derived font must remain under SIL OFL 1.1 and use an original family name containing neither `"Gentium"` nor `"SIL"`.
- **Runner-Up: Noto Serif / Noto Sans** *(`notofonts/latin-greek-cyrillic`, v2.015)* — Actively maintained (commits through December 2026), editable `.glyphspackage` sources compiled via `fontmake`/`gftools`, complete `U+0370–03FF`, `U+1F00–1FFF`, and `U+0300–036F` polytonic coverage with solid `ccmp`/`mark`/`mkmk` anchors, and **no Reserved Font Name**. Offers both Serif and Sans masters in one repository if a SaySans-style sans-serif companion is desired later, though its default vertical metrics are tighter and its Greek forms are less tailored to classical/biblical reading than Gentium. **License impact**: SIL OFL 1.1 (no RFN; migrated from legacy Apache 2.0).

!!! info "Non-OFL Base Font Check"
    **No production-grade MIT or Apache 2.0 base font exists for Biblical (polytonic) Greek.** Every major formerly Apache-2.0 Google family with polytonic Greek (`Noto Serif`/`Noto Sans`, `Roboto` v3, `Tinos`, `Arimo`) has migrated to **SIL OFL 1.1**. The archived `googlefonts/roboto-2` (Apache 2.0) lacks full `U+1F00–1FFF` polytonic support, and remaining non-OFL fonts (`DejaVu` under Bitstream Vera/Arev; `GNU FreeFont` under GPLv3+FE, unmaintained since 2012) are neither MIT/Apache-2.0 nor production-grade for editable polytonic OpenType engineering.

---

## Candidate Comparison Table

| Font | License (SPDX) | Reserved Font Name (RFN) | Editable Source Format | Target Script Coverage | Mark/Anchor Quality | Active Maintenance | Upstream Link |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Gentium** *(Pick)* | `OFL-1.1` | `"Gentium"`, `"SIL"` | UFO3 + `.designspace` + `.feax` (`source/masters/*.ufo`, `grk_compose.feax`) | Complete `U+0370–03FF`, `U+1F00–1FFF`, `U+0300–036F`, plus editorial/archaic Greek | Excellent: dedicated `grk_compose.feax` NFC/NFD decomp/recomp, full `mark`/`mkmk`, generous vertical headroom (`winAscent 2600` / `winDescent 1445` at 2048 UPM) | Active (v7.000 Jun 2025; commits Dec 2026) | [silnrsi/font-gentium](https://github.com/silnrsi/font-gentium) |
| **Noto Serif / Noto Sans** *(Runner-Up)* | `OFL-1.1` | None | `.glyphspackage` (`fontmake`/`gftools`) | Complete `U+0370–03FF`, `U+1F00–1FFF`, `U+0300–036F` (both Serif and Sans in one repo) | Strong: full precomposed polytonic + `ccmp`/`mark`/`mkmk` anchors; tighter default vertical metrics than Gentium | Active (v2.015; commits Dec 2026) | [notofonts/latin-greek-cyrillic](https://github.com/notofonts/latin-greek-cyrillic) |
| **EB Garamond** | `OFL-1.1` | None | `.glyphs` + `instance_ufos/` (`fontmake`) | Complete `U+0370–03FF`, `U+1F00–1FFF`, `U+0300–036F` (*Grecs du Roi*-inspired forms) | Good: precomposed polytonic + `ccmp`/`mark`; higher stroke contrast and tighter Renaissance vertical metrics leave less room for inline cues | Moderate (commits Mar 2026; no formal GitHub release) | [octaviopardo/EBGaramond12](https://github.com/octaviopardo/EBGaramond12) |
| **Libertinus Serif** | `OFL-1.1` | `"Linux Libertine"`, `"Biolinum"`, `"STIX Fonts"` | FontForge `.sfd` + `.fea` (`sources/features/`) | Complete `U+0370–03FF`, `U+1F00–1FFF`, `U+0300–036F` | Good: solid `ccmp.fea` and `mark`/`mkmk` positioning; `.sfd` pipeline is less ergonomic for `ufo2ft`/`fontmake` automation | Low/Stable (v7.051 Sep 2024; last push Oct 2024) | [alerque/libertinus](https://github.com/alerque/libertinus) |
| **Cardo** | `OFL-1.1` | None | `.glyphs` in archived GF fork (incomplete TODOs); upstream distributes compiled `.ttf` only | Complete `U+0370–03FF`, `U+1F00–1FFF`, `U+0300–036F` + scholarly/papyrus signs (no Bold Italic) | Fair: strong precomposed glyphs, weaker NFD combining-mark `GPOS` and legacy build hygiene | Unmaintained (upstream v1.045 2011; GF repo archived Mar 2021) | [googlefonts/CardoFont](https://github.com/googlefonts/CardoFont) / [scholarsfonts.net](https://scholarsfonts.net/cardofnt.html) |
| **GFS Didot** | `OFL-1.1` | `"GFS Didot"` | Binary OTF/TTF only (`librefonts` has `.ttx` XML dumps only) | Complete precomposed `U+0370–03FF`, `U+1F00–1FFF`; limited combining `U+0300–036F` | Weak for NFD: relies on precomposed glyphs with minimal/absent `GPOS` `mark`/`mkmk` anchors | Stale (`librefonts` mirror last updated Oct 2014) | [greekfontsociety-gfs.gr](https://www.greekfontsociety-gfs.gr/) / [librefonts/gfsdidot](https://github.com/librefonts/gfsdidot) |
| **GFS Neohellenic** | `OFL-1.1` | `"GFS Neohellenic"` | Binary OTF/TTF only (`librefonts` has `.ttx` XML dumps only) | Complete precomposed `U+0370–03FF`, `U+1F00–1FFF`; limited combining `U+0300–036F` | Weak for NFD: clean humanist sans aesthetic, but lacks editable sources and robust NFD `GPOS` anchors | Stale (`librefonts` mirror last updated Oct 2014) | [greekfontsociety-gfs.gr](https://www.greekfontsociety-gfs.gr/) / [librefonts/gfsneohellenic](https://github.com/librefonts/gfsneohellenic) |

---

## Excluded / Incompatible Notable Fonts

- **SBL Greek** ([sbl-site.org](https://www.sbl-site.org/educational/BiblicalFonts_SBLGreek.aspx)): Excluded—governed by a proprietary **SBL Font EULA** (Tiro Typeworks / Society of Biblical Literature) that prohibits redistributing modified or derivative fonts and assigns derivative copyright to Tiro Typeworks.
- **Brill** ([brill.com](https://brill.com/page/BrillFont)): Excluded—proprietary non-commercial license prohibiting modification and redistribution.
- **GNU FreeFont / FreeSerif** ([gnu.org/software/freefont](https://www.gnu.org/software/freefont/)): Excluded—licensed under **GPLv3 + Font Exception** (copyleft, not OFL/MIT/Apache), FontForge `.sfd`-only, and unmaintained since 2012.
- **DejaVu Serif / DejaVu Sans** ([dejavu-fonts/dejavu-fonts](https://github.com/dejavu-fonts/dejavu-fonts)): Excluded—custom Bitstream Vera + Arev license (not standard MIT/Apache/OFL), `.sfd`-only, lower typographic readability for sustained polytonic Greek, and maintenance-only.
- **Roboto v2 (Archived Apache-2.0)** ([googlefonts/roboto-2](https://github.com/googlefonts/roboto-2)): Excluded—archived repository with incomplete `U+1F00–1FFF` polytonic coverage; maintained Roboto v3 (`googlefonts/roboto-3-classic`), `Arimo`, and `Tinos` have all moved to **OFL-1.1**.

---

## Canonical Polytonic Test Passages

All passages must be tested in **both NFC and NFD** normalization forms to verify identical shaping, anchor attachment, and cue placement.

### Passage 1 — Diphthongs, Breathings, Iota Subscript & Vowel Length (John 1:1–2, 14)

> Ἐν ἀρχῇ ἦν ὁ λόγος, καὶ ὁ λόγος ἦν πρὸς τὸν θεόν… οὗτος ἦν ἐν ἀρχῇ… καὶ ἐσκήνωσεν ἐν ἡμῖν.

- **Precomposed stacked top + bottom marks**: `ἀρχῇ` (`ῇ` = `U+1FC7`, eta + circumflex + iota subscript).
- **Rough vs. smooth breathing + circumflex**: `ἦν` (`U+1F26`, smooth), `οὗτος` (`U+1F57`, rough on 2nd vowel of diphthong `ου`), `ἡμῖν` (`U+1F21`, rough).
- **Diphthongs**: `καὶ` (`αι`), `οὗτος` (`ου` with breathing + circumflex on `υ`).
- **Short vs. long vowel contrast**: `ὁ λόγος` (`ο`) vs. `ἐσκήνωσεν` (`η`, `ω`), `θεόν` (`ε`, `ο`).

### Passage 2 — Initial Rough Rho, Diaeresis Breaking Diphthong, Gamma-Nasal & Triple-Stacked `ᾧ` (Matt 3:3, 17; Luke 1:19)

> οὗτος γάρ ἐστιν ὁ ῥηθεὶς διὰ Ἠσαΐου τοῦ προφήτου… ἐν ᾧ εὐδόκησα… εὐαγγελίσασθαί σοι.

- **Triple-stacked breathing + circumflex + iota subscript**: `ᾧ` (`U+1FA7` NFC; `U+03C9 U+0314 U+0342 U+0345` NFD)—stresses top and bottom vertical zones simultaneously.
- **Initial rough rho**: `ῥηθεὶς` (`ῥ` = `U+1FE5`, `/rh/` or `/h/` onset cue) + diphthong `εὶ`.
- **Diaeresis breaking a vowel pair**: `Ἠσαΐου` (`αΐ` = `U+03B1` + `U+0390` NFC / `U+03B9 U+0308 U+0301` NFD)—must **not** trigger the `αι` diphthong cue.
- **Gamma-nasal + diphthongs**: `εὐαγγελίσασθαί` (`εὐ` diphthong, `γγ` = `/ŋg/` gamma-nasal, `αί` diphthong).

### Passage 3 — Triple-Stacked `ᾄ`, Full Gamma-Nasal Set & `ωϋ` Diaeresis (Eph 5:19 + NT/LXX Probes)

> ᾄδοντες καὶ ψάλλοντες τῇ καρδίᾳ ὑμῶν τῷ κυρίῳ· ἀνάγκη, ἔλεγχος, σάλπιγξ, Μωϋσῆς, υἱός.

- **Triple-stacked alpha**: `ᾄ` (`U+1F84` NFC; `U+03B1 U+0313 U+0301 U+0345` NFD)—smooth breathing + acute + iota subscript.
- **Silent iota subscript across all three carriers**: `ᾄδοντες` (`ᾳ`), `τῇ` (`ῃ`), `καρδίᾳ` (`ᾳ`), `τῷ κυρίῳ` (`ῳ`).
- **Complete gamma-nasal set**: `γγ` (Passage 2), `ἀνάγκη` (`γκ` = `/ŋk/`), `ἔλεγχος` (`γχ` = `/ŋkʰ/`), `σάλπιγξ` (`γξ` = `/ŋks/`).
- **Additional diphthong/diaeresis probes**: `Μωϋσῆς` (`ωϋ` with `U+03CB` diaeresis), `υἱός` (`υι` diphthong with rough breathing on `ι` = `U+1F31`), `ὑμῶν` (`ὑ` = `U+1F51`).

---

## Greek Open Questions

| Question | Why It Matters | Proposed Default | Needs Human Decision? |
| :--- | :--- | :--- | :--- |
| **1. NFC vs. NFD shaping parity (`ᾧ`, `ᾄ`, `ῥ`)** | NT/LXX corpora mix NFC (`U+1FA7`) and NFD (`ω` + `U+0314` + `U+0342` + `U+0345`) strings; naive `GSUB` rules matching only precomposed codepoints break on NFD (and vice versa). | Normalize inside `ccmp` first (reusing Gentium's `grk_compose.feax` to compose canonical NFD sequences into precomposed glyphs before downstream phonetic `calt`/`GSUB` lookups run), and test every canonical passage in both NFC and NFD. | No |
| **2. Vertical clearance when both top and bottom zones are occupied (`ᾧ`, `ᾄ`)** | On `ᾧ` or `ᾄ`, breathing + circumflex/acute occupy the top zone and iota subscript occupies the bottom zone—naively placing phonetic cues directly above or below collides with marks or clips at line boundaries. | Dedicate a consistent **below-baseline cue lane** below the descender/iota-subscript clearance (leveraging Gentium's `winDescent = 1445`), shifting the cue slightly lower via `GPOS` when iota subscript is present—or use a subtle tint/badge on the base glyph itself for silent iota subscript so it does not compete for vertical space. | **Yes** (visual design sign-off in Phase 2) |
| **3. Ambiguous dichronous vowels (`α`, `ι`, `υ`) without macrons** | Unlike `ε`/`η` and `ο`/`ω`, pure `GSUB` cannot infer whether un-macroned `α`, `ι`, `υ` is short or long without a morphological lexicon (e.g., `λύω` vs. `ἔλυσα`). | Do **not** guess dichronous length in pure `GSUB`; display explicit length cues only for unambiguously short (`ε`, `ο`) vs. long (`η`, `ω`) vowels, circumflex-forced long vowels, and text carrying explicit Unicode macrons/breves (`ᾱ`/`ᾰ`). | No |
| **4. Diphthong vs. diaeresis (`αϊ`, `οϊ`, `ωϋ`) and breathing-on-second-vowel rules** | A diphthong (`αι`, `ει`, `οι`, `υι`, `αυ`, `ευ`, `ηυ`, `ου`) must **not** fire when the second vowel carries a diaeresis (`Ἠσαΐου`, `Μωϋσῆς`) or when the first vowel carries an accent/breathing indicating hiatus (`αΐ`, `άι`). | Match diphthongs strictly when the second vowel has **no diaeresis** (`U+0308` / `ϊ` / `ϋ` / `ΐ` / `ΰ`) and the first vowel carries no breathing or acute/circumflex/grave accent; allow breathings and accents on the second vowel (`οὗτος`, `εὐαγγελίσασθαί`, `υἱός`) as valid diphthongs. | No |
| **5. Erasmian default vs. `ss01` Reconstructed Koine (Buth) scope** | Erasmian distinguishes nearly every vowel/diphthong (`αι` ≠ `ε`, `ει` ≠ `ι`, `β/γ/δ` = stops), whereas Buth's Reconstructed Koine merges `αι` ≈ `ε`, `ει` ≈ `ι`, shifts `β/γ/δ` toward fricatives, and alters `αυ`/`ευ` glides. | Ship **Erasmian** as the Phase 2 default (`calt`), and scope `ss01` (Reconstructed Koine / Buth) as a clean alternate `GSUB` lookup table reusing the same glyph-cue geometry with remapped cue assignments in Phase 3/4. | **Yes** (confirm Buth vs. Imperial Koine exact phonology table before Phase 3) |

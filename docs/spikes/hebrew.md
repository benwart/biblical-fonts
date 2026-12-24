# Hebrew Font Selection Spike

Evaluation of open-source Masoretic base fonts, *niqqud*/*te'amim* `GPOS` anchor coverage, pure-`GSUB` limits for *sheva* and *qamats qatan*, and RTL `COLR` shaping risks for [Biblical Hebrew](../fonts/hebrew.md). For repo-wide licensing and shared `COLR`/pipeline decisions, see [Spikes Overview](index.md).

## Recommended Pick, Runner-Up & Shaping Oracle

- **Recommended Pick: Noto Serif Hebrew** *(`notofonts/hebrew`, SIL OFL 1.1, no RFN)* — The only actively maintained, modern-source (`.glyphs`, `fontmake`/`ufo2ft`-ready) SIL OFL 1.1 serif family shipping **full 88/88 `U+0590–05FF` Masoretic coverage including all 31/31 cantillation marks (`U+0591–05AF`)**, explicit `U+05C7` (*qamats qatan*), *rafe* (`U+05BF`), *maqaf* (`U+05BE`), *sof pasuq* (`U+05C3`), and *meteg* (`U+05BD`). Provides multi-anchor `mark`/`mkmk` tables (`top`, `topleft`, `topright`, `bottom`, `bottomleft`, `center`, `hiriq`) and variable/multi-weight masters. Its `.glyphs` source makes patching upstream anchor edge cases (`notofonts/hebrew` issues `#50`, `#58`, `#61`) and injecting `COLR` v0 + `CPAL` layers straightforward. **License impact**: Derivative builds remain under **SIL OFL 1.1** (no RFN restriction, though we will still use an original family name).
- **Runner-Up (SIL OFL 1.1): Ezra SIL** *(v2.51, `software.sil.org/ezra`, SIL OFL 1.1, RFNs `"SIL"`, `"Ezra"`)* — Offers classic *Biblia Hebraica Stuttgartensia* (BHS) square letterforms and mature VOLT cantillation placement, but is **frozen since October 2007** and distributes only legacy FontLab + Microsoft VOLT source archives—requiring Windows VOLT or lossy `fontTools` decompilation for a modern `COLR` pipeline.
- **Shaping & QA Oracle (GPLv2+FE): Taamey D** *(`bdenckla/MAM-basics`)* — Actively maintained (December 2026) and the gold standard for Leningrad Codex (*Miqra according to the Masorah*) cantillation `GPOS` collision avoidance. Licensed under **GPL-2.0-or-later WITH Font-exception-2.0** with FontForge `.sfd` sources—use as a **shaping/QA reference oracle** rather than an OFL-1.1 base.

!!! info "Non-OFL Base Font Check"
    **No production-grade MIT or Apache 2.0 Biblical Hebrew base font exists.** Google Noto Hebrew migrated from legacy Apache 2.0 to **SIL OFL 1.1**; every viable open-source Biblical Hebrew font with full *niqqud* + *te'amim* is either **SIL OFL 1.1** (`Noto Serif Hebrew`, `Noto Sans Hebrew`, `Ezra SIL`, `Cardo`) or **GPL-2.0-or-later WITH Font-exception-2.0** (`Taamey D`, Culmus `Taamey Frank CLM` / `Taamey David CLM` / `Keter YG`). Only standalone OpenType layout logic (`TiroTypeworks/hebotl`, VOLT `.vtp`) is MIT-licensed, not font outlines/glyphs.

---

## Candidate Comparison Table

| Font | License (SPDX) | Reserved Font Name (RFN) | Editable Source Format | Target Script Coverage | Mark/Anchor Quality | Active Maintenance | Upstream Link |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Noto Serif Hebrew** *(Pick)* | `OFL-1.1` | None (verified in `OFL.txt`) | `.glyphs` (`fontmake`/`ufo2ft` YAML pipeline) | Full `U+0590–05FF` (88/88): consonants + 5 sofit, full *niqqud*, `U+05C7`, *dagesh*, *shin*/*sin*, *rafe*, *maqaf*, *sof pasuq*, *meteg*, **31/31 *te'amim* (`U+0591–05AF`)** | Good multi-anchor `mark`/`mkmk` (`top`, `topleft`, `topright`, `bottom`, `bottomleft`, `center`, `hiriq`); minor known overlaps (`#50` shin+holam, `#58` segol+meteg) patchable in `.glyphs` | **Active** (Oct 2026 commits, FontBakery CI) | [notofonts/hebrew](https://github.com/notofonts/hebrew) |
| **Noto Sans Hebrew** | `OFL-1.1` | None (verified in `OFL.txt`) | `.glyphs` (`fontmake`/`ufo2ft` YAML pipeline) | Full `U+0590–05FF` (88/88), including **31/31 *te'amim* (`U+0591–05AF`)** and `U+05C7` | Good (`top`, `topleft`, `topright`, `bottom`, `bottom_1`, `bottomleft`, `center`); sans geometry offers cleaner small-size hint legibility if a sans companion is ever desired | **Active** (Oct 2026 commits, FontBakery CI) | [notofonts/hebrew](https://github.com/notofonts/hebrew) |
| **Ezra SIL** *(OFL Runner-Up)* | `OFL-1.1` | `"SIL"`, `"Ezra"` | Legacy FontLab + Microsoft VOLT (`.vtp`) zip; no `.ufo`/`.glyphs` | Full `U+0590–05FF` (BHS letterforms + `Ezra SIL SR` variant, full *niqqud* + **31/31 *te'amim***) | Strong BHS-grade VOLT `mark`/`mkmk` positioning; generous vertical clearance; aging 2007 tables lack modern variable/weight masters | **Unmaintained** (final v2.51, Oct 2007) | [software.sil.org/ezra](https://software.sil.org/ezra/) |
| **Taamey D** *(Shaping Oracle / GPL)* | `GPL-2.0-or-later WITH Font-exception-2.0` | None (GPLv2+FE) | FontForge `.sfd` + `.fea` + Python FontForge build scripts | Full Masoretic / Leningrad Codex (`U+0590–05FF`, **31/31 *te'amim***, MAM edge cases) | **Best-in-class** `GPOS` collision avoidance; automated QA against the entire Leningrad Codex (MAM) | **Active** (Dec 2026 commits) | [bdenckla/MAM-basics](https://github.com/bdenckla/MAM-basics/tree/main/Taamey-D) |
| **Taamey Frank CLM / Taamey David CLM** | `GPL-2.0-or-later WITH Font-exception-2.0` | None (GPLv2+FE) | FontForge `.sfd` | Full Masoretic (`U+0590–05FF`, **31/31 *te'amim***) | Very good (wider spacing specifically for *te'amim*), but superseded by `Taamey D` on Leningrad Codex edge cases | **Unmaintained** upstream (Culmus packaging 0.140, Aug 2024) | [culmus.sourceforge.io/taamim](https://culmus.sourceforge.io/taamim/) |
| **Cardo** | `OFL-1.1` | `"Cardo"` (on scholarsfonts.net; omitted in GF mirror) | **TTF-only** publicly (no public `.ufo`/`.glyphs`/`.sfd` repo) | `U+0590–05FF` consonants, *niqqud*, and cantillation glyphs present | Weak/incomplete complex `mark`/`mkmk` stacking for *te'amim* + *niqqud* combinations | **Unmaintained** (v1.04, 2011) | [scholarsfonts.net/cardofnt.html](https://scholarsfonts.net/cardofnt.html) |
| **Frank Ruhl Libre** | `OFL-1.1` | None (verified in `OFL.txt`) | `.glyphs` (`FrankRuhlLibre.glyphs`) | Consonants + *niqqud* only — **0/31 *te'amim* (`U+0591–05AF`)** | Good modern *niqqud* anchors; **fails Biblical *te'amim* requirement** | Low (Feb 2024) | [fontef/frankruhllibre](https://github.com/fontef/frankruhllibre) |
| **David Libre** | `OFL-1.1` | `"Hadash"`, `"Gentium"`, `"SIL"` | `.glyphs` (`DavidLibre.glyphs`) | Consonants + *niqqud* only — **0/31 *te'amim* (`U+0591–05AF`)** | Good modern *niqqud* anchors; **fails Biblical *te'amim* requirement** | Low (Feb 2024) | [meirsadan/david-libre](https://github.com/meirsadan/david-libre) |

---

## Excluded / Incompatible Notable Fonts

- **SBL Hebrew / SBL BibLit**: Excluded—distributed under the custom **SBL Fonts EULA** (Tiro Typeworks), which strictly **forbids redistributing modified or derivative fonts** and assigns copyright of any modifications to Tiro Typeworks.
- **Frank Ruhl Libre & David Libre**: Excluded—**0/31 coverage of cantillation marks (`U+0591–05AF`)**, causing `.notdef` boxes on standard Masoretic texts (BHS/WLC/MAM).
- **Cardo**: Excluded as base—**TTF-only** (no public editable source), unmaintained since 2011, and weaker stacked *te'amim* `GPOS` positioning.
- **Culmus `Keter YG`, `Shofar`, `Hadasim CLM`, `Taamey Ashkenaz`**: Excluded as base—**GPLv2 + Font Exception** (copyleft mismatch with SIL OFL 1.1) and legacy FontForge `.sfd` tooling; `Taamey D` already supersedes the Culmus *Taamey* line for QA reference.

---

## Canonical Masoretic Test Passages

### Passage 1 — Genesis 1:1–2 (Vocal *Sheva*, *Begadkefat*, Quiescent `א`, *Shin* + *Te'amim*, Furtive *Patah*)

<div class="rtl-sample" dir="rtl" lang="he">
בְּרֵאשִׁ֖ית בָּרָ֣א אֱלֹהִ֑ים אֵ֥ת הַשָּׁמַ֖יִם וְאֵ֥ת הָאָֽרֶץ׃ וְהָאָ֗רֶץ הָיְתָ֥ה תֹ֙הוּ֙ וָבֹ֔הוּ וְחֹ֖שֶׁךְ עַל־פְּנֵ֣י תְה֑וֹם וְר֣וּחַ אֱלֹהִ֔ים מְרַחֶ֖פֶת עַל־פְּנֵ֥י הַמָּֽיִם׃
</div>

- **Exercises**: Word-initial vocal *sheva* (`בְּ`, `וְ`, `מְ`), *begadkefat* *dagesh kal* vs. fricative (`בְּ`/`בָּ` vs. `בֹ֔`), quiescent *alef* (`בָּרָ֣א`), *shin* dot + upper/lower *te'amim* (`שִׁ֖`, `שָּׁ`), *meteg* (`הָאָֽרֶץ`, `הַמָּֽיִם`), word-final silent *sheva* (`וְחֹ֖שֶׁךְ`), *maqaf* (`עַל־`), and **furtive *patah*** (`וְר֣וּחַ`, `U+05D7` + `U+05B7`, pronounced `/ruach/` before final `ח`).

### Passage 2 — Deuteronomy 6:4–5 (*Shin* vs. *Sin*, *Qamats Qatan* before *Maqaf*, *Sheva* Chains, *Shureq*)

<div class="rtl-sample" dir="rtl" lang="he">
שְׁמַ֖ע יִשְׂרָאֵ֑ל יְהוָ֥ה אֱלֹהֵ֖ינוּ יְהוָ֥ה ׀ אֶחָֽד׃ וְאָ֣הַבְתָּ֔ אֵ֖ת יְהוָ֣ה אֱלֹהֶ֑יךָ בְּכָל־לְבָבְךָ֥ וּבְכָל־נַפְשְׁךָ֖ וּבְכָל־מְאֹדֶֽךָ׃
</div>

- **Exercises**: *Shin* (`שְׁ`, `U+05C1`) vs. *sin* (`שׂ`, `U+05C2`), **proclitic *qamats qatan* before *maqaf*** (`בְּכָל־` / `וּבְכָל־`, `U+05B8` -> `/o/`), medial silent *sheva* before *begadkefat* with *dagesh kal* (`וְאָ֣הַבְתָּ֔`), multiple *shevas* in one word (`לְבָבְךָ֥`, `נַפְשְׁךָ֖`), *shureq* (`וּ`), and *paseq* (`׀`, `U+05C0`).

### Passage 3 — Proverbs 1:7 + High-Risk Ambiguity Mini-Suite

<div class="rtl-sample" dir="rtl" lang="he">
חָכְמָ֥ה וּמוּסָ֖ר אֱוִילִ֣ים בָּֽזוּ׃
</div>

- **Exercises**: *Qamats qatan* before silent *sheva* (`חָכְמָ֥ה`, *chokhmah*) contrasted with *meteg*-marked *qamats gadol* (`בָּֽזוּ`, *bazu*).
- **Additional Pure-GSUB Stress & Exception Probes**:
  - `יִשְׁמְרוּ` (consecutive *shevas*: 1st silent, 2nd vocal) & `יְדַבְּרוּ` (*dagesh chazak* on *begadkefat* after vowel -> vocal *sheva*).
  - `וַיָּקָם` (*vayyaqom*, retracted penult stress -> *qamats qatan*) vs. `קָם` (*qam*, stressed -> *qamats gadol*).
  - `זָכְרָה` (true minimal pair when un-metegged: *zakherah* vs. *zokhrah*).
  - `קָדָשִׁים` (*qodashim*), `שָׁרָשִׁים` (*shorashim*), `בָּתִּים` (*battim*) — high-frequency lexical exceptions.

---

## Deep Dive: Pure-`GSUB` Limits (*Sheva* & *Qamats Qatan*)

### 1. Deterministic Structural Rules Pure `GSUB` Handles Reliably

- **Vocal *sheva* (*sheva na*)**:
  - Word-initial (or post-*maqaf*) *sheva* (`בְּרֵאשִׁית`).
  - Second of two consecutive mid-word *shevas* (`יִשְׁמְרוּ`).
  - *Sheva* under any non-*begadkefat* consonant with *dagesh* (`הַמְּלָכִים`, unambiguously *dagesh chazak*).
  - *Sheva* under a *begadkefat* letter with *dagesh* immediately preceded by a **vowel** (`יְדַבְּרוּ`, *dagesh chazak*).
  - *Sheva* after an explicitly long vowel (*tsere*, *holam*, *shureq*, *hiriq-yod*, *tsere-yod*, *holam-vav*) or any vowel carrying *meteg* (`U+05BD`, e.g., `הָֽיְתָה`).
  - *Sheva* between two identical consonants (`הַלְלוּ`).
- **Silent *sheva* (*sheva nach*)**:
  - Word-final *sheva* (`וְחֹשֶׁךְ`, `אַתְּ`).
  - First of two consecutive mid-word *shevas*.
  - *Sheva* after an unambiguous short vowel (*patah*, *segol*, *qubuts*, *hiriq* without `י` or *meteg*) on a non-geminated consonant.
- ***Qamats qatan* (`/o/`)**:
  - Explicit **`U+05C7`** (100% deterministic in modern WLC/MAM encodings).
  - `U+05B8` before *hatef-qamats* (`U+05B3`, e.g., `פָּעֳלוֹ`).
  - `U+05B8` in a closed syllable before *maqaf* (`U+05BE`) without *meteg* (`כָּל־`).
  - `U+05B8` before a consonant + silent *sheva* without *meteg* (`חָכְמָה`, high-precision heuristic).

### 2. Hard Ambiguity Limits Without Morphology or Stress

- **Un-metegged `U+05B8` + *sheva* minimal pairs**: `זָכְרָה` (*zakherah* "she remembered" = *qamats gadol* + vocal *sheva* vs. *zokhrah* "remember!" = *qamats qatan* + silent *sheva*) are byte-identical when *meteg* and `U+05C7` are absent.
- **Unstressed final closed syllables without *te'amim***: `וַיָּקָם` (*vayyaqom*, retracted stress -> `/o/`) vs. `קָם` (*qam*, stressed -> `/a/`). When *te'amim* appear on the penult (`יָּ`), `GSUB` can detect retracted stress; in plain *niqqud*-only text, it cannot.
- **Medial *sheva* (*sheva merachef*)**: Forms like `בִּרְכוֹת` / `מַלְכֵי` (short vowel + *sheva* + non-*dagesh* *begadkefat*) behave phonologically as silent in Standard Academic Israeli pronunciation but historically reduced in Tiberian.
- **Lexical Masoretic exceptions**: `בָּתִּים` (*battim*, `/a/` despite closed geminated syllable), `קָדָשִׁים` (*qodashim*, `/o/` in open syllable), `שָׁרָשִׁים` (*shorashim*, `/o/`), `אָנָּא`, `לָמָּה`, `יָמָּה`.

### 3. Recommended Three-Tier Mitigation Strategy

1. **Tier 1 (Explicit Unicode/Masoretic cues)**: Always honor `U+05C7`, *meteg* (`U+05BD`), and *te'amim* stress positions (`U+0591–05AF`) first.
2. **Tier 2 (Structural `calt` rules)**: Handle all deterministic contexts listed above.
3. **Tier 3 (Bounded SaySans-style `GSUB` word-exception trie)**: **Viable and recommended.** A compact contextual lookup table for the ~40–80 highest-frequency Masoretic exceptions (`קָדָשִׁים`, `שָׁרָשִׁים`, `בָּתִּים`, `וַיָּקָם`, `וַיָּמָת`, `וַיָּשָׁב`, `אָנָּא`, `לָמָּה`, `יָמָּה`, etc.) using `lookupflag UseMarkFilteringSet` (so cantillation marks are ignored during word matching) adds only a few kilobytes to `GSUB` and executes in microseconds. Unresolvable bare minimal pairs (`זָכְרָה` without *meteg*/`U+05C7`) should fall back cleanly to neutral/default styling rather than guessing falsely.

---

## RTL `COLR` v0 + `GPOS` Shaping Considerations

- **Four-Band Vertical Congestion**: Full Masoretic Hebrew occupies four vertical mark zones simultaneously: Band +2 (upper *te'amim*), Band +1 (*holam*, *shin*/*sin* dots, *rafe*), Band -1 (*niqqud*, *meteg*), and Band -2 (lower *te'amim*). Adding extra stacked phonetic glyphs above/below will collide unless line height is expanded aggressively.
- **Zero-Collision Primary Strategy**: Use **`COLR` v0 + `CPAL` color differentiation directly on existing marks and bases** (distinct hues for vocal vs. silent *sheva*, *qamats gadol* vs. *qamats qatan*, muted tone for quiescent *matres lectionis*, *shin* vs. *sin* dot tint) so horizontal advance and vertical clearance stay intact. Reserve extra micro-markers only for high-value directional cues like **furtive *patah*** (e.g., a compact left-pointing indicator attached via `mkmk` in Band -1/-2).
- **HarfBuzz vs. CoreText Risks**: HarfBuzz applies Hebrew-specific canonical mark reordering (`hb-ot-shape-complex-hebrew`), whereas CoreText applies Apple's Unicode normalization and has historical edge cases when `COLR` glyphs participate in chained `GSUB` -> `GPOS` `mark`/`mkmk` lookups in RTL runs. All rules must target canonical combining class (CCC) order, and Phase 2 must run side-by-side `hb-view` (HarfBuzz) vs. macOS CoreText visual regression tests on all three canonical passages.

---

## Hebrew Open Questions

| Question | Why It Matters | Proposed Default | Needs Human Decision? |
| :--- | :--- | :--- | :--- |
| **1. Base font choice: `Noto Serif Hebrew` vs. `Ezra SIL`** | `Noto Serif Hebrew` gives modern `.glyphs` sources, variable weights, no RFN, and active CI, whereas `Ezra SIL` gives classic BHS square forms at the cost of frozen 2007 FontLab/VOLT sources. | **Pick `Noto Serif Hebrew`** (`notofonts/hebrew`) and patch its known anchor overlaps (`#50`, `#58`, `#61`) in `.glyphs`. | **Yes** (visual aesthetic preference: modern Noto Serif vs. BHS-style Ezra) |
| **2. Scope of `GSUB` word-exception trie for *qamats qatan* / *sheva*** | Pure structural `GSUB` misses ~40–80 high-frequency Masoretic exceptions (`קָדָשִׁים`, `בָּתִּים`, `וַיָּקָם` without *te'amim*). | Include a **bounded ~50-word `GSUB` exception trie** (with `UseMarkFilteringSet` to ignore *te'amim*), while honoring `U+05C7` + *meteg* + *te'amim* first. | No (confirm if strict zero-lexicon purity is preferred) |
| **3. Handling of un-metegged minimal pairs (e.g., `זָכְרָה`)** | Without *meteg* or `U+05C7`, pure `GSUB` cannot distinguish *zakherah* vs. *zokhrah*; forcing a hint risks teaching the wrong pronunciation. | Apply the heuristic only when unambiguous (or when *meteg*/*te'amim*/`U+05C7` is present); otherwise render in **neutral/default color** or document the *meteg* requirement. | No (safe pedagogical default) |
| **4. Visual encoding in congested Masoretic lines (color-only vs. micro-markers)** | Four vertical mark bands (*niqqud* + upper/lower *te'amim*) leave minimal room for extra stacked glyphs without inflating line height. | **Color-first via `COLR` v0** on existing marks/letters (vocal/silent *sheva*, *qamats qatan*, quiescent letters, *dagesh*), plus a single compact micro-cue for **furtive *patah***. | **Yes** (design/accessibility trade-off: color-only needs shape/opacity fallback for colorblind users) |
| **5. `ss01` Reconstructed Tiberian *sheva merachef* & *begadkefat* scope** | Standard Academic (Israeli) treats `ג ד ת` without fricative distinction and *sheva merachef* as silent; Tiberian distinguishes all 6 *begadkefat* and *rafe*. | Ship **Standard Academic** as default in Phase 2; defer full 6-*begadkefat* + Tiberian *sheva* distinctions to `ss01` in Phase 4. | No (matches `docs/fonts/hebrew.md`) |
| **6. CoreText vs. HarfBuzz RTL `COLR` v0 + `GPOS` verification gate** | CoreText has known RTL `COLR` + `mkmk` attachment edge cases that HarfBuzz (`hb-view`) alone will not catch. | Require **both `hb-view` and macOS CoreText** screenshot diffs on the 3 canonical passages before any Phase 2 Hebrew release. | No (essential QA gate) |

# Biblical Hebrew

A dedicated right-to-left (RTL) font for **pointed Biblical Hebrew** (the Masoretic Text of the Hebrew Bible / Tanakh) that renders standard Unicode Hebrew with niqqud while visually clarifying context-dependent pronunciation rules.

!!! success "Approved Starter Base Font"
    - **Base Font**: **Noto Serif Hebrew** (`notofonts/hebrew`)
    - **License**: `SIL OFL 1.1` (`LICENSE-OFL.txt`; bundle upstream copyright and `OFL.txt` with releases)
    - **RFN Constraint**: None (no Reserved Font Name declared upstream; derived family named `Lectio Hebrew`).
    - **Build Pipeline**: Compiled from pinned Noto Serif Hebrew `v2.004` via `fontTools` + `feaLib` (`GSUB` `ccmp`/`calt`, `GPOS` `MarkBasePos`, `COLR` v0, `CPAL` v1)
    - **Spike Reference**: See [Hebrew Font Selection Spike](../spikes/hebrew.md) for the candidate comparison, Masoretic test passages, pure-`GSUB` *sheva*/*qamats qatan* analysis, and open questions.

## Live Interactive Specimen

Type or edit any pointed Biblical Hebrew text below to test live RTL OpenType `calt` contextual substitutions, `GPOS` mark positioning, and `COLR` v0 / `CPAL` v1 color palettes directly in your browser.

<div class="lectio-specimen" data-lectio-specimen data-lectio-font="hebrew" data-lectio-palette="auto" data-lectio-calt="on">
  <div class="lectio-specimen__toolbar">
    <div class="lectio-specimen__presets" role="group" aria-label="Sample Hebrew passages">
      <button type="button" class="lectio-specimen__preset" data-lectio-preset="hebrew_gen1" aria-pressed="true">Genesis 1:1 (WLC)</button>
      <button type="button" class="lectio-specimen__preset" data-lectio-preset="hebrew_gen1_2" aria-pressed="false">Genesis 1:1–2</button>
      <button type="button" class="lectio-specimen__preset" data-lectio-preset="hebrew_shema" aria-pressed="false">Shema (Deut 6:4–5)</button>
      <button type="button" class="lectio-specimen__preset" data-lectio-preset="hebrew_prov1" aria-pressed="false">Prov 1:7 &amp; Pairs</button>
    </div>
    <div class="lectio-specimen__controls">
      <label class="lectio-specimen__control">
        <span>Palette</span>
        <select class="lectio-specimen__select" data-lectio-palette-select aria-label="Font color palette">
          <option value="auto" selected>Auto (Theme)</option>
          <option value="dark">Dark Amber (Palette 0)</option>
          <option value="light">Light Ochre (Palette 1)</option>
          <option value="off">Hints Off (Palette 2)</option>
        </select>
      </label>
      <label class="lectio-specimen__control">
        <input type="checkbox" data-lectio-calt-toggle checked>
        <span><code>calt</code> Cues</span>
      </label>
      <label class="lectio-specimen__control">
        <span>Size</span>
        <input type="range" class="lectio-specimen__range" data-lectio-size-range min="20" max="48" value="32" aria-label="Specimen font size">
        <span data-lectio-size-value>32px</span>
      </label>
    </div>
  </div>
  <div class="lectio-specimen__stage">
    <textarea class="lectio-specimen__input" data-lectio-input dir="rtl" lang="he" spellcheck="false" aria-label="Editable Lectio Hebrew specimen">בְּרֵאשִׁ֖ית בָּרָ֣א אֱלֹהִ֑ים אֵ֥ת הַשָּׁמַ֖יִם וְאֵ֥ת הָאָֽרֶץ׃</textarea>
  </div>
  <div class="lectio-specimen__footer">
    Rendered with <code>LectioHebrew-Regular.woff2</code> (<code>COLR</code> v0 + <code>CPAL</code> v1, RTL). Toggle <code>calt</code> to verify zero line-reflow.
  </div>
</div>

## Unicode & Script Scope

The font targets pointed Masoretic Hebrew encoded in standard Unicode:

- **Hebrew Block** (`U+0590–U+05FF`):
  - All 22 consonants plus the 5 final (*sofit*) forms (`ך`, `ם`, `ן`, `ף`, `ץ`).
  - *Niqqud* vowel points (patah, qamats, segol, tsere, hiriq, holam, qubuts, shureq, sheva, and hatef compound vowels).
  - Consonant modifiers: *dagesh* / *mappiq* (`ּ`), *shin* dot (`ׁ`), *sin* dot (`ׂ`), and *rafe* (`ֿ`).
  - Punctuation and connectors: *maqaf* (`־`), *sof pasuq* (`׃`), and *meteg* / *silluq* (`ֽ`).
- **Cantillation Marks (*Te'amim*)**: Preserved and positioned cleanly without colliding with pronunciation hints, even when cantillation marks are present in the source text.

## Pronunciation System Choices

| System | Description | Planned Role |
| :--- | :--- | :--- |
| **Standard Academic (Israeli-aligned)** | Widely taught in modern seminaries and university Biblical Hebrew courses; clear five-vowel system with standard *begadkefat* distinctions (`ב`, `כ`, `פ`) and consistent stress marking. | **Primary default** for initial release. |
| **Reconstructed Tiberian** | Distinguishes all six *begadkefat* stops/fricatives, guttural articulation, and historical vowel length distinctions. | Planned alternate via OpenType stylistic set (`ss01`). |

## Visual Rendering & Display Goals

Hebrew reading difficulty rarely comes from isolated consonant shapes—it comes from **contextual rules** where the same mark represents two different sounds. The font targets these exact ambiguities:

1. **Vocal vs. Silent *Sheva* (`ְ`)**: Visually distinguish *sheva na* (pronounced) from *sheva nach* (silent syllable closer) based on syllable context, initial position, doubled letters, and preceding short/long vowels.
2. ***Qamats Gadol* vs. *Qamats Qatan* (`ָ`)**: Visually separate the `/a/` (*qamats gadol*) from the `/o/` (*qamats qatan*) in closed, unstressed syllables (e.g., `כָּל־`, `חָכְמָה`).
3. ***Begadkefat* & *Dagesh* Cues**: Distinguish soft vs. hard pronunciation on `ב`/`בּ`, `כ`/`כּ`, `פ`/`פּ` (and optionally `ג`, `ד`, `ת`), and signal *dagesh chazak* (gemination) vs. *dagesh kal*.
4. **Silent & Quiescent Letters**: Subtle muted styling for *matres lectionis* (vowel letters like quiescent `א`, final `ה`, or `ו`/`י` acting purely as vowels) so readers immediately see which letters carry consonantal sound.
5. ***Shin* (`שׁ`) vs. *Sin* (`שׂ`) & Furtive *Patah***: High-clarity cues for *shin* (`/sh/`) vs. *sin* (`/s/`) and for furtive *patah* before final gutturals (`ח`, `ע`, `הּ`), which is pronounced *before* the consonant.
6. **Strict RTL Shaping Integrity**: All GSUB/GPOS rules and `COLR` layers are authored and tested for right-to-left HarfBuzz and CoreText shaping without reversing mark attachment order.

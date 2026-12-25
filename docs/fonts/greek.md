# Biblical Greek (Koine)

A dedicated font for **Koine Greek** (the Greek of the New Testament and the Septuagint) that renders standard polytonic Unicode Greek while visually surfacing pronunciation cues for learners and readers.

!!! success "Approved Starter Base Font"
    - **Base Font**: **Gentium v7** (SIL Global)
    - **License**: `SIL OFL 1.1` (`LICENSE-OFL.txt`; bundle upstream copyright and `OFL.txt` with releases)
    - **RFN Constraint**: Reserved Font Names `"Gentium"` and `"SIL"` — derived font must use an original family name (`Lectio Greek`).
    - **Build Pipeline**: Compiled from pinned Gentium `v7.000` via `fontTools` + `feaLib` (`GSUB` `ccmp`/`calt`, `COLR` v0, `CPAL` v1)
    - **Spike Reference**: See [Greek Font Selection Spike](../spikes/greek.md) for the candidate comparison, canonical polytonic test passages, and open questions.

## Live Interactive Specimen

Type or edit any polytonic Koine Greek text below to test live OpenType `ccmp`/`calt` contextual substitutions and `COLR` v0 / `CPAL` v1 color palettes directly in your browser.

<div class="lectio-specimen" data-lectio-specimen data-lectio-font="greek" data-lectio-palette="auto" data-lectio-calt="on">
  <div class="lectio-specimen__toolbar">
    <div class="lectio-specimen__presets" role="group" aria-label="Sample Greek passages">
      <button type="button" class="lectio-specimen__preset" data-lectio-preset="greek_john316" aria-pressed="true">John 3:16 (Koine)</button>
      <button type="button" class="lectio-specimen__preset" data-lectio-preset="greek_john1" aria-pressed="false">John 1:1–2, 14</button>
      <button type="button" class="lectio-specimen__preset" data-lectio-preset="greek_probes" aria-pressed="false">Probes &amp; Diaeresis</button>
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
        <input type="range" class="lectio-specimen__range" data-lectio-size-range min="18" max="42" value="28" aria-label="Specimen font size">
        <span data-lectio-size-value>28px</span>
      </label>
    </div>
  </div>
  <div class="lectio-specimen__stage">
    <textarea class="lectio-specimen__input" data-lectio-input lang="grc" spellcheck="false" aria-label="Editable Lectio Greek specimen">Οὕτως γὰρ ἠγάπησεν ὁ θεὸς τὸν κόσμον, ὥστε τὸν υἱὸν τὸν μονογενῆ ἔδωκεν, ἵνα πᾶς ὁ πιστεύων εἰς αὐτὸν μὴ ἀπόληται ἀλλʼ ἔχῃ ζωὴν αἰώνιον.</textarea>
  </div>
  <div class="lectio-specimen__footer">
    Rendered with <code>LectioGreek-Regular.woff2</code> (<code>COLR</code> v0 + <code>CPAL</code> v1). Toggle <code>calt</code> to verify zero line-reflow.
  </div>
</div>

## Unicode & Script Scope

The font targets standard normalized polytonic Greek text:

- **Greek and Coptic** (`U+0370–U+03FF`): Base uppercase and lowercase letters, final sigma (`ς`), and standard punctuation.
- **Greek Extended** (`U+1F00–U+1FFF`): Precomposed vowels with breathing marks (smooth `᾿` / rough `῾`), accents (acute, grave, circumflex), and iota subscript (`ͅ`).
- **Combining Diacritical Marks** (`U+0300–U+036F`): Decomposed (NFD) polytonic sequences, normalized consistently during shaping so both NFC and NFD texts render identically.

## Pronunciation System Choices

Biblical Greek is taught using several pronunciation conventions. Rather than forcing an undocumented hybrid, this project defines a clear primary target and plans for alternative conventions via OpenType stylistic sets:

| System | Description | Planned Role |
| :--- | :--- | :--- |
| **Erasmian** | Traditional academic system assigning distinct sounds to each vowel and diphthong; widely used in North American seminaries and introductory grammars. | **Primary default** (maximizes one-to-one visual distinction between spelled vowels). |
| **Reconstructed Koine (e.g., Buth)** | Historically reconstructed 1st-century phonology reflecting mergers in progress during the Roman era (fricative voiced stops, raised diphthongs). | Planned alternate via OpenType stylistic set (`ss01`). |
| **Modern Greek** | Contemporary Greek pronunciation with full iotacism and fricative stops. | Out of scope for initial milestones; possible future stylistic set. |

## Visual Rendering & Display Goals

The visual cues focus on the contextual patterns that slow down readers of Koine Greek:

1. **Diphthongs**: Contextual cues spanning two-vowel pairs (`αι`, `ει`, `οι`, `υι`, `αυ`, `ευ`, `ηυ`, `ου`) so they read as a single sound unit rather than two separate vowels, while respecting diaeresis (`¨`) when vowels are pronounced separately.
2. **Breathing Marks**: Clear visual emphasis on **rough breathing** (`῾` = `/h/` onset, including initial `ῥ`) versus unobtrusive **smooth breathing** (`᾿` = silent).
3. **Gamma-Nasals**: Contextual substitution highlighting `γ` as `/ŋ/` ("ng") before velars (`γγ`, `γκ`, `γξ`, `γχ`).
4. **Silent / Subtle Marks**: Visual distinction for **iota subscript** (`ᾳ`, `ῃ`, `ῳ`), which is traditionally silent in pronunciation while remaining grammatically significant.
5. **Vowel Quality & Length**: Subtle differentiation between short (`ε`, `ο`) and long (`η`, `ω`) vowels, and accent-driven syllable stress cues.
6. **Stable Metrics**: Pronunciation hints sit in dedicated vertical clearance (similar to Say Sans) so Greek letterforms remain crisp, familiar, and horizontally stable.

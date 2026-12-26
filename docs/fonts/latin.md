# Biblical / Ecclesiastical Latin

A dedicated font for **Biblical and Ecclesiastical Latin** (the Latin Vulgate and liturgical texts) that renders standard Latin script while displaying contextual pronunciation cues as you read or type.

!!! success "Approved Starter Base Font"
    - **Base Font**: **Source Serif 4** (Adobe)
    - **License**: `SIL OFL 1.1` (`LICENSE-OFL.txt`; bundle upstream copyright and `OFL.txt` with releases)
    - **RFN Constraint**: Reserved Font Name `"Source"` — derived font must use an original family name (`Lectio Latin`).
    - **Build Pipeline**: Compiled from pinned Source Serif 4 `4.005R` via `fontTools` + `feaLib` (`GSUB` `ccmp`/`calt`, `COLR` v0, `CPAL` v1)
    - **Spike Reference**: See [Latin Font Selection Spike](../spikes/latin.md) for the candidate comparison, Vulgate/liturgical test passages, and open questions.

## Live Interactive Specimen

Type or edit any Ecclesiastical Latin text below to test live OpenType `calt` contextual substitutions and `COLR` v0 / `CPAL` v1 color palettes directly in your browser.

<div class="lectio-specimen" data-lectio-specimen data-lectio-font="latin" data-lectio-palette="auto" data-lectio-calt="on">
  <div class="lectio-specimen__toolbar">
    <div class="lectio-specimen__presets" role="group" aria-label="Sample Latin passages">
      <button type="button" class="lectio-specimen__preset" data-lectio-preset="vulgate" aria-pressed="true">Vulgate John 1:1–5</button>
      <button type="button" class="lectio-specimen__preset" data-lectio-preset="liturgical" aria-pressed="false">Liturgical Composite</button>
      <button type="button" class="lectio-specimen__preset" data-lectio-preset="exceptions" aria-pressed="false">ti Exceptions &amp; Greek Loans</button>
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
      <div class="lectio-tts-controls" data-lectio-tts-group>
        <button type="button" class="lectio-audio-btn lectio-tts-btn" data-lectio-tts-play aria-label="Listen to Latin specimen text" aria-pressed="false">
          <span class="lectio-audio-btn__icon" aria-hidden="true"></span>
          <span class="lectio-audio-btn__label">Listen</span>
        </button>
        <label class="lectio-specimen__control lectio-tts-speed">
          <span>Speed</span>
          <input type="range" class="lectio-specimen__range lectio-tts-rate" data-lectio-tts-rate min="0" max="3" step="1" value="2" list="lectio-tts-speed-stops-latin" aria-label="Latin playback speed" aria-valuetext="1x">
          <datalist id="lectio-tts-speed-stops-latin">
            <option value="0" label="0.5x"></option>
            <option value="1" label="0.75x"></option>
            <option value="2" label="1x"></option>
            <option value="3" label="1.5x"></option>
          </datalist>
          <span class="lectio-tts-rate-value" data-lectio-tts-rate-value>1x</span>
        </label>
        <span class="lectio-tts-status" data-lectio-tts-status role="status" aria-live="polite"></span>
      </div>
    </div>
  </div>
  <div class="lectio-specimen__stage">
    <textarea class="lectio-specimen__input" data-lectio-input lang="la" spellcheck="false" aria-label="Editable Lectio Latin specimen">In princípio erat Verbum, et Verbum erat apud Deum, et Deus erat Verbum. Hoc erat in princípio apud Deum. Ómnia per ipsum facta sunt: et sine ipso factum est nihil, quod factum est. In ipso vita erat, et vita erat lux hóminum: et lux in ténebris lucet, et ténebræ eam non comprehendérunt.</textarea>
  </div>
  <div class="lectio-specimen__footer">
    Rendered with <code>LectioLatin-Regular.woff2</code> (<code>COLR</code> v0 + <code>CPAL</code> v1). Toggle <code>calt</code> to verify zero line-reflow.
  </div>
</div>

!!! tip "Hear John 3:16 & Explore All Phonetic Cues"
    New to the micro-text labels? See the [Phonetic Legend](../phonetics.md) for every vowel, consonant, and modifier sound across Greek, Hebrew, and Latin, including [Audio Attribution & Licenses](../phonetics.md#audio-attribution-licenses).

    **John 3:16 opening (Vulgate)** (<span class="lectio-inline-demo" data-lectio-font="latin" lang="la">Sic enim Deus dilexit mundum</span>): <button type="button" class="lectio-audio-btn" data-audio-id="p_latin_john316" aria-label="Play Latin phrase John 3:16 opening" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button>

## How to Read the Marks (Above & Below)

Because Latin shares the English alphabet, **Lectio Latin** uses **Say Sans selective cues**: letters that match everyday English pronunciation stay completely unmarked, while non-obvious Ecclesiastical sounds get uniform above-line cues without changing advance widths or reflowing text.

### Lane & Color Map

| Lane / Position | Font Units | Color Role | What Appears Here |
| :--- | :--- | :--- | :--- |
| **Above Text Cues** | `y = 1100` (scale `0.46`) | **Primary Accent** — <span class="color-chip color-chip--amber"></span>`#F5A524` (dark) / <span class="color-chip color-chip--ochre"></span>`#C8750B` (light) | Contextual micro-text cues for palatalized consonants, digraphs, Greek loans, and `mihi`/`nihil` (`ch`, `tch`, `j`, `sh`, `ksh`, `ny`, `ts`, `k`, `f`, `t`, `e`) |
| **Above Stress Bar** | `y = 980` (`200 × 56`) | **Primary Accent** — <span class="color-chip color-chip--amber"></span>`#F5A524` (dark) / <span class="color-chip color-chip--ochre"></span>`#C8750B` (light) | Horizontal stress bar emphasizing liturgical acute accents (`á`, `é`, `í`, `ó`, `ú`) |
| **Muted Glyph Overlay** | On base `h`/`H` | **Muted Silent** — <span class="color-chip color-chip--slate"></span>`#64748B` | Recolors silent `h` / `H` directly on the glyph with no text label |

### Palatalized Consonants & Clusters

Before front vowels (`e`, `i`, `æ`, `œ`, `y`), Ecclesiastical Latin softens `c`, `cc`, `g`, `sc`, and `xc`:

| Pattern / Rule | Live Lectio Demo | What You See | Sound | Audio |
| :--- | :--- | :--- | :--- | :--- |
| **`c` before front vowel** → `ch` | <span class="lectio-inline-demo" data-lectio-font="latin" lang="la">caelum</span>, <span class="lectio-inline-demo" data-lectio-font="latin" lang="la">lucet</span> | Above: amber `ch` (`y = 1100`) | `/tʃ/` (as in *church*) | <button type="button" class="lectio-audio-btn" data-audio-id="d_ch" aria-label="Play pronunciation for ch" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| **`cc` before front vowel** → `tch` | <span class="lectio-inline-demo" data-lectio-font="latin" lang="la">ecce</span> | Above: amber `tch` (`y = 1100`) | `/ttʃ/` (as in *match*) | <button type="button" class="lectio-audio-btn" data-audio-id="d_tch" aria-label="Play pronunciation for tch" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| **`g` before front vowel** → `j` | <span class="lectio-inline-demo" data-lectio-font="latin" lang="la">regina</span>, <span class="lectio-inline-demo" data-lectio-font="latin" lang="la">genus</span> | Above: amber `j` (`y = 1100`) | `/dʒ/` (as in *judge*) | <button type="button" class="lectio-audio-btn" data-audio-id="d_j" aria-label="Play pronunciation for j" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| **`sc` before front vowel** → `sh` | <span class="lectio-inline-demo" data-lectio-font="latin" lang="la">descendit</span> | Above: amber `sh` (`y = 1100`) | `/ʃ/` (as in *ship*) | <button type="button" class="lectio-audio-btn" data-audio-id="d_sh" aria-label="Play pronunciation for sh" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| **`xc` before front vowel** → `ksh` | <span class="lectio-inline-demo" data-lectio-font="latin" lang="la">excelsis</span> | Above: amber `ksh` (`y = 1100`) | `/kʃ/` (as in *bookshop*) | <button type="button" class="lectio-audio-btn" data-audio-id="d_ksh" aria-label="Play pronunciation for ksh" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |

### Digraphs, Greek Loans & Exceptions

| Pattern / Rule | Live Lectio Demo | What You See | Sound | Audio |
| :--- | :--- | :--- | :--- | :--- |
| **`ae`/`æ` & `oe`/`œ`** → `e` (blocked by diaeresis) | <span class="lectio-inline-demo" data-lectio-font="latin" lang="la">caelis</span>, <span class="lectio-inline-demo" data-lectio-font="latin" lang="la">cœli</span> (vs. <span class="lectio-inline-demo" data-lectio-font="latin" lang="la">Israël</span>) | Above: amber `e` (`y = 1100`); unmarked when diaeresis breaks pair | `/e/` (pure "e", as in *met*) | <button type="button" class="lectio-audio-btn" data-audio-id="v_e" aria-label="Play pronunciation for e" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| **`gn`** → `ny` | <span class="lectio-inline-demo" data-lectio-font="latin" lang="la">Agnus</span> | Above: amber `ny` (`y = 1100`) | `/ɲ/` (as in *canyon*) | <button type="button" class="lectio-audio-btn" data-audio-id="d_ny" aria-label="Play pronunciation for ny" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| **`ti` + vowel** → `ts` (except after `s`, `t`, `x`) | <span class="lectio-inline-demo" data-lectio-font="latin" lang="la">gratia</span>, <span class="lectio-inline-demo" data-lectio-font="latin" lang="la">oratio</span> (vs. <span class="lectio-inline-demo" data-lectio-font="latin" lang="la">ostium</span>) | Above: amber `ts` (`y = 1100`); unmarked after `s`/`t`/`x` | `/ts/` (as in *cats*) | <button type="button" class="lectio-audio-btn" data-audio-id="d_ts" aria-label="Play pronunciation for ts" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| **Greek `ch`** → `k` | <span class="lectio-inline-demo" data-lectio-font="latin" lang="la">Christus</span> | Above: amber `k` (`y = 1100`) | `/k/` (as in *king*) | <button type="button" class="lectio-audio-btn" data-audio-id="c_k" aria-label="Play pronunciation for k" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| **Greek `ph`** → `f` | <span class="lectio-inline-demo" data-lectio-font="latin" lang="la">propheta</span> | Above: amber `f` (`y = 1100`) | `/f/` (as in *fish*) | <button type="button" class="lectio-audio-btn" data-audio-id="c_f" aria-label="Play pronunciation for f" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| **Greek `th`** → `t` | <span class="lectio-inline-demo" data-lectio-font="latin" lang="la">theologia</span> | Above: amber `t` (`y = 1100`) | `/t/` (as in *top*) | <button type="button" class="lectio-audio-btn" data-audio-id="c_t" aria-label="Play pronunciation for t" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| **Silent `h`** vs. **`mihi` / `nihil`** | <span class="lectio-inline-demo" data-lectio-font="latin" lang="la">hominum</span> vs. <span class="lectio-inline-demo" data-lectio-font="latin" lang="la">mihi</span>, <span class="lectio-inline-demo" data-lectio-font="latin" lang="la">nihil</span> | On glyph: muted slate `h`; above: amber `k` in `mihi`/`nihil` | Silent `h`; `/k/` (as in *king*) in `mihi`/`nihil` | <button type="button" class="lectio-audio-btn" data-audio-id="c_k" aria-label="Play pronunciation for hard h in mihi and nihil" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| **Liturgical Acute Stress** | <span class="lectio-inline-demo" data-lectio-font="latin" lang="la">diléxit</span>, <span class="lectio-inline-demo" data-lectio-font="latin" lang="la">princípio</span> | Above: amber horizontal stress bar (`y = 980`) | Stressed syllable (as in *diléxit*) | <button type="button" class="lectio-audio-btn" data-audio-id="m_stress" aria-label="Play pronunciation for acute stress bar" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |

## Unicode & Script Scope

- **Basic Latin** (`U+0020–U+007E`): Full uppercase and lowercase Latin alphabet and standard punctuation.
- **Latin-1 Supplement** (`U+0080–U+00FF`): Ligatures (`æ`, `œ`), acute stress accents (`á`, `é`, `í`, `ó`, `ú`) commonly printed in liturgical and Vulgate study editions, and diaereses (`ë`, `ï`) used to break diphthongs.
- **Latin Extended-A** (`U+0100–U+017F`): Optional vowel macrons (`ā`, `ē`, `ī`, `ō`, `ū`) when present in pedagogical texts.

## Pronunciation System Choices

| System | Description | Planned Role |
| :--- | :--- | :--- |
| **Ecclesiastical (Italianate / Liturgical)** | Traditional church pronunciation used for reading the Latin Vulgate and liturgical texts; soft palatalized `c`/`g` before front vowels, `ae`/`oe` merged to `/e/`, and `ti` + vowel as `/tsi/`. | **Primary default** for this font. |
| **Restored Classical** | Reconstructed 1st-century BCE Roman pronunciation (hard `c`/`g` everywhere, `v` as `/w/`, distinct `ae`/`oe` diphthongs). | Planned alternate via OpenType stylistic set (`ss01`). |

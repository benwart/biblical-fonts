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
      <div class="lectio-tts-controls" data-lectio-tts-group>
        <button type="button" class="lectio-audio-btn lectio-tts-btn" data-lectio-tts-play aria-label="Listen to Hebrew specimen text" aria-pressed="false">
          <span class="lectio-audio-btn__icon" aria-hidden="true"></span>
          <span class="lectio-audio-btn__label">Listen</span>
        </button>
        <label class="lectio-specimen__control lectio-tts-speed">
          <span>Speed</span>
          <input type="range" class="lectio-specimen__range lectio-tts-rate" data-lectio-tts-rate min="0" max="3" step="1" value="2" list="lectio-tts-speed-stops-hebrew" aria-label="Hebrew playback speed" aria-valuetext="1x">
          <datalist id="lectio-tts-speed-stops-hebrew">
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
    <textarea class="lectio-specimen__input" data-lectio-input dir="rtl" lang="he" spellcheck="false" aria-label="Editable Lectio Hebrew specimen">בְּרֵאשִׁ֖ית בָּרָ֣א אֱלֹהִ֑ים אֵ֥ת הַשָּׁמַ֖יִם וְאֵ֥ת הָאָֽרֶץ׃</textarea>
  </div>
  <div class="lectio-specimen__footer">
    Rendered with <code>LectioHebrew-Regular.woff2</code> (<code>COLR</code> v0 + <code>CPAL</code> v1, RTL). Toggle <code>calt</code> to verify zero line-reflow.
  </div>
</div>

!!! tip "Hear Genesis 1:1 & Explore All Phonetic Cues"
    New to the micro-text labels? See the [Phonetic Legend](../phonetics.md) for every vowel, consonant, and modifier sound across Greek, Hebrew, and Latin, including [Audio Attribution & Licenses](../phonetics.md#audio-attribution-licenses).

    **Genesis 1:1 opening** (<span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">בְּרֵאשִׁית בָּרָא אֱלֹהִים</span>): <button type="button" class="lectio-audio-btn" data-audio-id="p_hebrew_gen1" aria-label="Play Hebrew phrase Genesis 1:1 opening" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button>

## How to Read the Marks (Above & Below)

Hebrew reading difficulty rarely comes from isolated consonant shapes—it comes from **contextual rules** where the same mark represents two different sounds. **Lectio Hebrew** separates consonant cues, vowel cues, gemination, and silent letters across **three vertical lanes** and **three color roles** while preserving strict right-to-left (RTL) shaping order in HarfBuzz and CoreText.

### Three Vertical Lanes & Three Color Roles

| Lane / Position | Font Units | Color Role | What Appears Here |
| :--- | :--- | :--- | :--- |
| **Upper-Staggered** | `y = 1320` (scale `0.34`) | **Primary Accent** — <span class="color-chip color-chip--amber"></span>`#F5A524` (dark) / <span class="color-chip color-chip--ochre"></span>`#C8750B` (light) | `2x` gemination cue (*dagesh chazak*) stacked cleanly above the consonant label |
| **Above Consonant** | `y = 980` | **Primary Accent** (<span class="color-chip color-chip--amber"></span>`#F5A524` / <span class="color-chip color-chip--ochre"></span>`#C8750B`) vs. **Secondary Accent** (<span class="color-chip color-chip--sky"></span>`#38BDF8` dark / <span class="color-chip color-chip--deep-sky"></span>`#0284C7` light) | Amber/ochre marks contextual disambiguations (`b`, `k`, `p`, `sh`); sky/deep sky marks default consonants and soft *begadkefat* (`v`, `kh`, `f`, `s`, and base consonant labels) |
| **Below Niqqud** | `y = -620` | **Primary Accent** (<span class="color-chip color-chip--amber"></span>`#F5A524` / <span class="color-chip color-chip--ochre"></span>`#C8750B`) vs. **Secondary Accent** (<span class="color-chip color-chip--sky"></span>`#38BDF8` / <span class="color-chip color-chip--deep-sky"></span>`#0284C7`) | Amber/ochre highlights contextual vowels (vocal *sheva* `eh`, *qamats qatan* `o`, furtive *patah* `←` + `a`); sky/deep sky marks default *niqqud* vowels (`a`, `eh`, `ay`, `ee`, `o`, `oh`, `oo`) |
| **Muted Glyph / Mark Overlay** | On base glyph or mark | **Muted Silent** — <span class="color-chip color-chip--slate"></span>`#64748B` | Recolors silent *sheva*, quiescent *alef* (`א`), and silent final *he* (`ה`) with no text label |

### Contextual Disambiguations (Amber Primary Accent)

Amber/ochre cues flag places where context changes how a consonant or vowel point is pronounced:

| Pattern / Rule | Live Lectio Demo | What You See | Sound | Audio |
| :--- | :--- | :--- | :--- | :--- |
| **Vocal *Sheva* (*sheva na*)** | <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">בְּרֵאשִׁית</span> | Below: amber `eh` (`y = -620`) | `/ɛ/` (short "eh", as in *bet*) | <button type="button" class="lectio-audio-btn" data-audio-id="v_eh" aria-label="Play pronunciation for vocal sheva eh" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| **Silent *Sheva* (*sheva nach*)** | <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">יִשְׁמְרוּ</span> | On mark: muted slate `ְ` (no label) | Silent syllable closer | — |
| ***Qamats Qatan*** (closed unstressed) | <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">חָכְמָה</span> | Below: amber `o` (`y = -620`) | `/o/` (short "o", as in *more*) | <button type="button" class="lectio-audio-btn" data-audio-id="v_o" aria-label="Play pronunciation for qamats qatan o" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| ***Qamats Gadol*** (standard) | <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">בָּרָא</span> | Below: sky `a` (`y = -620`) | `/a/` (as in *father*) | <button type="button" class="lectio-audio-btn" data-audio-id="v_a" aria-label="Play pronunciation for qamats gadol a" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| ***Begadkefat* Hard `בּ`** | <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">בָּרָא</span> | Above: amber `b` (`y = 980`) | `/b/` (as in *book*) | <button type="button" class="lectio-audio-btn" data-audio-id="c_b" aria-label="Play pronunciation for hard bet b" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| ***Begadkefat* Soft `ב`** | <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">טוֹב</span> | Above: sky `v` (`y = 980`) | `/v/` (as in *vine*) | <button type="button" class="lectio-audio-btn" data-audio-id="c_v" aria-label="Play pronunciation for soft vet v" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| ***Begadkefat* Hard `כּ`** | <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">כָּל־</span> | Above: amber `k` (`y = 980`) | `/k/` (as in *king*) | <button type="button" class="lectio-audio-btn" data-audio-id="c_k" aria-label="Play pronunciation for hard kaf k" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| ***Begadkefat* Soft `כ`** | <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">חָכְמָה</span> | Above: sky `kh` (`y = 980`) | `/x/` (velar fricative, as in *Bach*) | <button type="button" class="lectio-audio-btn" data-audio-id="d_kh" aria-label="Play pronunciation for soft khaf kh" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| ***Begadkefat* Hard `פּ`** | <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">פָּנִים</span> | Above: amber `p` (`y = 980`) | `/p/` (as in *peace*) | <button type="button" class="lectio-audio-btn" data-audio-id="c_p" aria-label="Play pronunciation for hard pe p" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| ***Begadkefat* Soft `פ`** | <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">נֶפֶשׁ</span> | Above: sky `f` (`y = 980`) | `/f/` (as in *fish*) | <button type="button" class="lectio-audio-btn" data-audio-id="c_f" aria-label="Play pronunciation for soft fe f" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| ***Dagesh Chazak* (Gemination)** | <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">הַשָּׁמַיִם</span> | Upper-staggered: amber `2x` (`y = 1320`) | Doubled consonant (as in *bookkeeper*) | <button type="button" class="lectio-audio-btn" data-audio-id="m_2x" aria-label="Play pronunciation for dagesh chazak 2x gemination" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| ***Shin* (`שׁ`)** | <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">שְׁמַע</span> | Above: amber `sh` (`y = 980`) | `/ʃ/` (as in *ship*) | <button type="button" class="lectio-audio-btn" data-audio-id="d_sh" aria-label="Play pronunciation for shin sh" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| ***Sin* (`שׂ`)** | <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">יִשְׂרָאֵל</span> | Above: sky `s` (`y = 980`) | `/s/` (as in *sun*) | <button type="button" class="lectio-audio-btn" data-audio-id="c_s" aria-label="Play pronunciation for sin s" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| **Furtive *Patah*** | <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">רוּחַ</span> | Below: amber `←` arrow + `a` (`y = -620`) | `/a/` pronounced *before* final guttural (*ru-akh*) | <button type="button" class="lectio-audio-btn" data-audio-id="m_furtive_patah" aria-label="Play pronunciation for furtive patah" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |

### Niqqud Vowels & Silent Letters

Default *niqqud* vowel cues render in sky/deep sky in the lower lane (`y = -620`), while silent letters drop into muted slate (`#64748B`) with no cue label:

| Pattern / Rule | Live Lectio Demo | What You See | Sound | Audio |
| :--- | :--- | :--- | :--- | :--- |
| **`a`** (*patah*, *qamats gadol*, *hataf patah*) | <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">בָּרָא</span> / <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">אַתָּה</span> | Below: sky `a` | `/a/` (as in *father*) | <button type="button" class="lectio-audio-btn" data-audio-id="v_a" aria-label="Play pronunciation for vowel a" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| **`eh`** (*segol*, *hataf segol*, vocal *sheva*) | <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">אֶרֶץ</span> / <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">אֱלֹהִים</span> | Below: sky `eh` (amber on vocal *sheva*) | `/ɛ/` (as in *bet*) | <button type="button" class="lectio-audio-btn" data-audio-id="v_eh" aria-label="Play pronunciation for vowel eh" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| **`ay`** (*tsere*) | <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">בְּרֵאשִׁית</span> | Below: sky `ay` | `/eɪ/` (as in *say*) | <button type="button" class="lectio-audio-btn" data-audio-id="v_ay" aria-label="Play pronunciation for vowel ay" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| **`ee`** (*hiriq*) | <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">בְּרֵאשִׁית</span> | Below: sky `ee` | `/i/` (as in *see*) | <button type="button" class="lectio-audio-btn" data-audio-id="v_ee" aria-label="Play pronunciation for vowel ee" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| **`o`** (*hataf qamats*, *qamats qatan*) | <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">חָכְמָה</span> / <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">אֳנִי</span> | Below: sky `o` (amber on *qamats qatan*) | `/o/` (as in *more*) | <button type="button" class="lectio-audio-btn" data-audio-id="v_o" aria-label="Play pronunciation for vowel o" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| **`oh`** (*holam*) | <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">אֱלֹהִים</span> / <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">טוֹב</span> | Below: sky `oh` | `/oʊ/` (as in *go*) | <button type="button" class="lectio-audio-btn" data-audio-id="v_oh" aria-label="Play pronunciation for vowel oh" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| **`oo`** (*qubuts*, *shuruq*) | <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">רוּחַ</span> / <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">שֻׁלְחָן</span> | Below: sky `oo` | `/u/` (as in *food*) | <button type="button" class="lectio-audio-btn" data-audio-id="v_oo" aria-label="Play pronunciation for vowel oo" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| **Quiescent *Alef* (`א`)** | <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">בָּרָא</span> | On glyph: muted slate `א` (no label) | Silent vowel letter | — |
| **Silent Final *He* (`ה`)** | <span class="lectio-inline-demo" data-lectio-font="hebrew" dir="rtl" lang="he">חָכְמָה</span> | On glyph: muted slate `ה` (no label) | Silent vowel letter | — |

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

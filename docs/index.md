# Biblical Language Fonts

Separate OpenType fonts for **Biblical Greek (Koine)**, **Biblical Hebrew**, and **Biblical / Ecclesiastical Latin** that render the original language text while visually displaying pronunciation cues as you read or type.

## Interactive Font Showcase

Try **Lectio Latin**, **Lectio Greek (Koine)**, and **Lectio Hebrew (Biblical)** live right in your browser. New to the cues? See the **[Phonetic Legend](phonetics.md)** for the complete above/below mark guide and playable audio for every sound across all three languages.

<div class="lectio-showcase">
  <section class="lectio-specimen" data-lectio-specimen data-lectio-font="latin" data-lectio-palette="auto" data-lectio-calt="on" aria-label="Lectio Latin live interactive showcase">
    <div class="lectio-showcase__card-header">
      <div class="lectio-showcase__title-group">
        <span class="lectio-showcase__title">Lectio Latin</span>
        <span class="lectio-badge lectio-badge--live">Available Now</span>
        <span class="lectio-showcase__meta">Base: Source Serif 4 &middot; SIL OFL 1.1</span>
      </div>
      <div class="lectio-showcase__link"><a href="fonts/latin/">Full Latin Docs &rarr;</a></div>
    </div>

    <div class="lectio-specimen__toolbar">
      <div class="lectio-showcase__pills" role="group" aria-label="Lectio Latin palette variations">
        <button type="button" class="lectio-showcase__pill" data-lectio-palette-btn="auto" aria-pressed="true">Auto (Theme)</button>
        <button type="button" class="lectio-showcase__pill" data-lectio-palette-btn="dark" aria-pressed="false">Dark Amber (Palette 0)</button>
        <button type="button" class="lectio-showcase__pill" data-lectio-palette-btn="light" aria-pressed="false">Light Ochre (Palette 1)</button>
        <button type="button" class="lectio-showcase__pill" data-lectio-palette-btn="off" aria-pressed="false">Hints Off (Palette 2)</button>
      </div>
      <div class="lectio-specimen__controls">
        <label class="lectio-specimen__control">
          <input type="checkbox" data-lectio-calt-toggle checked>
          <span><code>calt</code> Cues</span>
        </label>
        <label class="lectio-specimen__control">
          <span>Size</span>
          <input type="range" class="lectio-specimen__range" data-lectio-size-range min="18" max="48" value="30" aria-label="Specimen font size">
          <span data-lectio-size-value>30px</span>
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
      <p class="lectio-showcase__reference" data-lectio-reference>John 3:16 &mdash; Biblia Sacra Vulgata</p>
      <textarea class="lectio-specimen__input" data-lectio-input lang="la" spellcheck="false" aria-label="Editable Lectio Latin scripture specimen">Sic enim Deus diléxit mundum, ut Fílium suum unigénitum daret: ut omnis qui credit in eum, non péreat, sed hábeat vitam ætérnam.</textarea>
    </div>

    <div class="lectio-showcase__preset-bar">
      <div class="lectio-specimen__presets" role="group" aria-label="Latin scripture presets">
        <button type="button" class="lectio-specimen__preset" data-lectio-preset="john316" aria-pressed="true">John 3:16 (Vulgate)</button>
        <button type="button" class="lectio-specimen__preset" data-lectio-preset="vulgate" aria-pressed="false">John 1:1&ndash;5 (Vulgate)</button>
        <button type="button" class="lectio-specimen__preset" data-lectio-preset="liturgical" aria-pressed="false">Liturgical</button>
        <button type="button" class="lectio-specimen__preset" data-lectio-preset="exceptions" aria-pressed="false">Exceptions &amp; Loans</button>
      </div>
      <span class="lectio-showcase__meta">Rendered live with <code>LectioLatin-Regular.woff2</code> (<code>COLR</code> v0 + <code>CPAL</code> v1). Toggle <code>calt</code> for zero line-reflow.</span>
    </div>
  </section>

  <section class="lectio-specimen" data-lectio-specimen data-lectio-font="greek" data-lectio-palette="auto" data-lectio-calt="on" aria-label="Lectio Greek live interactive showcase">
    <div class="lectio-showcase__card-header">
      <div class="lectio-showcase__title-group">
        <span class="lectio-showcase__title">Lectio Greek (Koine)</span>
        <span class="lectio-badge lectio-badge--live">Available Now</span>
        <span class="lectio-showcase__meta">Base: Gentium v7 &middot; SIL OFL 1.1</span>
      </div>
      <div class="lectio-showcase__link"><a href="fonts/greek/">Full Greek Docs &rarr;</a></div>
    </div>

    <div class="lectio-specimen__toolbar">
      <div class="lectio-showcase__pills" role="group" aria-label="Lectio Greek palette variations">
        <button type="button" class="lectio-showcase__pill" data-lectio-palette-btn="auto" aria-pressed="true">Auto (Theme)</button>
        <button type="button" class="lectio-showcase__pill" data-lectio-palette-btn="dark" aria-pressed="false">Dark Amber (Palette 0)</button>
        <button type="button" class="lectio-showcase__pill" data-lectio-palette-btn="light" aria-pressed="false">Light Ochre (Palette 1)</button>
        <button type="button" class="lectio-showcase__pill" data-lectio-palette-btn="off" aria-pressed="false">Hints Off (Palette 2)</button>
      </div>
      <div class="lectio-specimen__controls">
        <label class="lectio-specimen__control">
          <input type="checkbox" data-lectio-calt-toggle checked>
          <span><code>calt</code> Cues</span>
        </label>
        <label class="lectio-specimen__control">
          <span>Size</span>
          <input type="range" class="lectio-specimen__range" data-lectio-size-range min="18" max="48" value="30" aria-label="Greek specimen font size">
          <span data-lectio-size-value>30px</span>
        </label>
        <div class="lectio-tts-controls" data-lectio-tts-group>
          <button type="button" class="lectio-audio-btn lectio-tts-btn" data-lectio-tts-play aria-label="Listen to Greek specimen text" aria-pressed="false">
            <span class="lectio-audio-btn__icon" aria-hidden="true"></span>
            <span class="lectio-audio-btn__label">Listen</span>
          </button>
          <label class="lectio-specimen__control lectio-tts-speed">
            <span>Speed</span>
            <input type="range" class="lectio-specimen__range lectio-tts-rate" data-lectio-tts-rate min="0" max="3" step="1" value="2" list="lectio-tts-speed-stops-greek" aria-label="Greek playback speed" aria-valuetext="1x">
            <datalist id="lectio-tts-speed-stops-greek">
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
      <p class="lectio-showcase__reference" data-lectio-reference>John 3:16 &mdash; Greek New Testament (Koine)</p>
      <textarea class="lectio-specimen__input" data-lectio-input lang="grc" spellcheck="false" aria-label="Editable Lectio Greek scripture specimen">Οὕτως γὰρ ἠγάπησεν ὁ θεὸς τὸν κόσμον, ὥστε τὸν υἱὸν τὸν μονογενῆ ἔδωκεν, ἵνα πᾶς ὁ πιστεύων εἰς αὐτὸν μὴ ἀπόληται ἀλλʼ ἔχῃ ζωὴν αἰώνιον.</textarea>
    </div>

    <div class="lectio-showcase__preset-bar">
      <div class="lectio-specimen__presets" role="group" aria-label="Greek scripture presets">
        <button type="button" class="lectio-specimen__preset" data-lectio-preset="greek_john316" aria-pressed="true">John 3:16 (Koine)</button>
        <button type="button" class="lectio-specimen__preset" data-lectio-preset="greek_john1" aria-pressed="false">John 1:1&ndash;2, 14</button>
        <button type="button" class="lectio-specimen__preset" data-lectio-preset="greek_probes" aria-pressed="false">Probes &amp; Diaeresis</button>
      </div>
      <span class="lectio-showcase__meta">Rendered live with <code>LectioGreek-Regular.woff2</code> (<code>COLR</code> v0 + <code>CPAL</code> v1). Toggle <code>calt</code> for zero line-reflow.</span>
    </div>
  </section>

  <section class="lectio-specimen" data-lectio-specimen data-lectio-font="hebrew" data-lectio-palette="auto" data-lectio-calt="on" aria-label="Lectio Hebrew live interactive showcase">
    <div class="lectio-showcase__card-header">
      <div class="lectio-showcase__title-group">
        <span class="lectio-showcase__title">Lectio Hebrew (Biblical)</span>
        <span class="lectio-badge lectio-badge--live">Available Now</span>
        <span class="lectio-showcase__meta">Base: Noto Serif Hebrew &middot; SIL OFL 1.1</span>
      </div>
      <div class="lectio-showcase__link"><a href="fonts/hebrew/">Full Hebrew Docs &rarr;</a></div>
    </div>

    <div class="lectio-specimen__toolbar">
      <div class="lectio-showcase__pills" role="group" aria-label="Lectio Hebrew palette variations">
        <button type="button" class="lectio-showcase__pill" data-lectio-palette-btn="auto" aria-pressed="true">Auto (Theme)</button>
        <button type="button" class="lectio-showcase__pill" data-lectio-palette-btn="dark" aria-pressed="false">Dark Amber (Palette 0)</button>
        <button type="button" class="lectio-showcase__pill" data-lectio-palette-btn="light" aria-pressed="false">Light Ochre (Palette 1)</button>
        <button type="button" class="lectio-showcase__pill" data-lectio-palette-btn="off" aria-pressed="false">Hints Off (Palette 2)</button>
      </div>
      <div class="lectio-specimen__controls">
        <label class="lectio-specimen__control">
          <input type="checkbox" data-lectio-calt-toggle checked>
          <span><code>calt</code> Cues</span>
        </label>
        <label class="lectio-specimen__control">
          <span>Size</span>
          <input type="range" class="lectio-specimen__range" data-lectio-size-range min="20" max="52" value="34" aria-label="Hebrew specimen font size">
          <span data-lectio-size-value>34px</span>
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
      <p class="lectio-showcase__reference" data-lectio-reference>Genesis 1:1 &mdash; Westminster Leningrad Codex</p>
      <textarea class="lectio-specimen__input" data-lectio-input dir="rtl" lang="he" spellcheck="false" aria-label="Editable Lectio Hebrew scripture specimen">בְּרֵאשִׁ֖ית בָּרָ֣א אֱלֹהִ֑ים אֵ֥ת הַשָּׁמַ֖יִם וְאֵ֥ת הָאָֽרֶץ׃</textarea>
    </div>

    <div class="lectio-showcase__preset-bar">
      <div class="lectio-specimen__presets" role="group" aria-label="Hebrew scripture presets">
        <button type="button" class="lectio-specimen__preset" data-lectio-preset="hebrew_gen1" aria-pressed="true">Genesis 1:1 (WLC)</button>
        <button type="button" class="lectio-specimen__preset" data-lectio-preset="hebrew_gen1_2" aria-pressed="false">Genesis 1:1&ndash;2</button>
        <button type="button" class="lectio-specimen__preset" data-lectio-preset="hebrew_shema" aria-pressed="false">Shema (Deut 6:4&ndash;5)</button>
        <button type="button" class="lectio-specimen__preset" data-lectio-preset="hebrew_prov1" aria-pressed="false">Prov 1:7 &amp; Pairs</button>
      </div>
      <span class="lectio-showcase__meta">Rendered live with <code>LectioHebrew-Regular.woff2</code> (<code>COLR</code> v0 + <code>CPAL</code> v1, RTL). Toggle <code>calt</code> for zero line-reflow.</span>
    </div>
  </section>
</div>

## Vision

Learning to read the Bible in its original languages requires simultaneously recognizing unfamiliar scripts, contextual spelling rules, vowel systems, and pronunciation shifts. Traditional study tools separate the text from pronunciation via interlinear glosses or side-by-side transliterations, which pull the reader's eye away from the original script.

This project takes a different approach: **put the pronunciation hints directly inside the font itself**. When you type or open standard Unicode biblical text in any application or browser that supports OpenType color fonts, the font renders the authentic script alongside subtle, consistent visual cues showing how each letter, digraph, or mark sounds.

- **Authentic Unicode text**: No custom encoding or altered text—copying and pasting preserves the exact original Unicode characters.
- **Zero runtime dependencies**: Everything runs locally in the font's OpenType shaping and color tables, with no plugins, JavaScript libraries, or network calls.
- **Separate, script-focused fonts**: Each language ships as its own dedicated font family so shaping rules, metrics, and reading direction (LTR vs. RTL) stay clean and independent.

## Inspiration: Say Sans

This project is directly inspired by **[Say Sans](https://adam.am/saysans/)**, created by Adam Miribyan and released under the SIL Open Font License.

Say Sans demonstrates that a single OpenType color font (`COLR`/`CPAL`, distributed as `.ttf` and `.woff2`) can embed pronunciation intelligence directly into typography for American English:

- **Contextual pronunciation hints** rendered as compact, color-coded marks attached to letters when their sound is non-obvious.
- **Silent letter styling** and **stress cues** applied directly through OpenType substitution rules.
- **Stable horizontal metrics** so toggling or dialing down the help level never causes letters or line breaks to reflow.
- **Local-only execution**—one font file, nothing to sign up for, and nothing typed ever leaves the user's device.

Where Say Sans tackles English orthography, this repository applies the same font-native philosophy to the three classical languages of biblical study.

## The Three Fonts

| Font | Script | Direction | Primary Pronunciation Target | Key Visual Cues |
| :--- | :--- | :--- | :--- | :--- |
| [Biblical Greek (Koine)](fonts/greek.md) | Greek (Polytonic) | LTR | Erasmian (with Reconstructed Koine planned) | Diphthongs, rough/smooth breathings, gamma-nasals, vowel length, stress |
| [Biblical Hebrew](fonts/hebrew.md) | Hebrew (Pointed) | RTL | Standard Academic / Israeli-aligned (with Tiberian cues) | Vocal vs. silent sheva, qamats gadol vs. qatan, begadkefat dagesh, quiescent letters |
| [Biblical / Ecclesiastical Latin](fonts/latin.md) | Latin | LTR | Ecclesiastical (Italianate / Liturgical) | Palatalized `c`/`g`, digraphs (`ae`, `oe`, `gn`, `sc`, `ti`), silent `h`, syllable stress |

## How It Works

```mermaid
flowchart LR
    U["Standard Unicode Text"] --> S["OpenType GSUB / GPOS Shaping"]
    S --> C["COLR / CPAL Color Layers"]
    C --> R["Rendered Original Script + Pronunciation Cues"]
```

For technical details on the font compilation pipeline, OpenType tables, and project milestones, see [Architecture & Roadmap](architecture.md). For the complete guide to every above/below pronunciation cue with playable audio, see the [Phonetic Legend](phonetics.md). For Phase 1 machine-readable pronunciation rules and test corpora, see [Pronunciation Rule Specs](specs.md). For base-font candidate evaluations, see [Font Selection & Architecture Spikes](spikes/index.md), and for the **Lectio** brand marks and palette, see [Logo & Brand](logo.md).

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
    <textarea class="lectio-specimen__input" data-lectio-input lang="grc" spellcheck="false" aria-label="Editable Lectio Greek specimen">Οὕτως γὰρ ἠγάπησεν ὁ θεὸς τὸν κόσμον, ὥστε τὸν υἱὸν τὸν μονογενῆ ἔδωκεν, ἵνα πᾶς ὁ πιστεύων εἰς αὐτὸν μὴ ἀπόληται ἀλλʼ ἔχῃ ζωὴν αἰώνιον.</textarea>
  </div>
  <div class="lectio-specimen__footer">
    Rendered with <code>LectioGreek-Regular.woff2</code> (<code>COLR</code> v0 + <code>CPAL</code> v1). Toggle <code>calt</code> to verify zero line-reflow.
  </div>
</div>

!!! tip "Hear It & Look Up Any Cue"
    New to Lectio's cue labels? Browse every vowel, consonant, and audio clip in the unified [Phonetic Legend](../phonetics.md) (see [Audio Attribution & Licenses](../phonetics.md#audio-attribution-licenses)).

    **John 1:1 (Erasmian):** <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">Ἐν ἀρχῇ ἦν ὁ λόγος</span> <button type="button" class="lectio-audio-btn" data-audio-id="p_greek_john1" aria-label="Play pronunciation for John 1:1 in Koine Greek" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button>

## How to Read the Marks (Above & Below)

Lectio Greek separates contextual onset/cluster cues **above** the line from vowel, diphthong, and consonant readings **below** the line so polytonic accents and breathings remain unobstructed.

### Greek Lane & Color Map

| Lane (Font Units) | Color Role | What Appears Here |
| :--- | :--- | :--- |
| **Above (`y = 2040`)** | <span class="color-chip color-chip--amber" aria-hidden="true"></span>`#F5A524` / <span class="color-chip color-chip--ochre" aria-hidden="true"></span>`#C8750B` Primary Accent | Rough breathing (`h`), rough rho (`rh`), and gamma-nasals (`ng-g`, `ng-k`, `ng-ks`, `ng-kh`). |
| **Above (`y = 2040`)** | <span class="color-chip color-chip--slate" aria-hidden="true"></span>`#64748B` Muted Silent | Smooth breathing octagonal dot (signals no `/h/` onset). |
| **Below (`y = -1320`)** | <span class="color-chip color-chip--amber" aria-hidden="true"></span>`#F5A524` / <span class="color-chip color-chip--ochre" aria-hidden="true"></span>`#C8750B` Primary Accent | All vowel cues (`a`, `eh`, `ay`, `i`, `o`, `oh`, `u`), diphthongs (`eye`, `ay`, `oy`, `wee`, `ow`, `eu`, `ay-oo`, `oo`), macron/breve length cues (`long`/`short`), and consonant labels (`b`–`ps`). |
| **Below (`y = -650`)** | <span class="color-chip color-chip--slate" aria-hidden="true"></span>`#64748B` Muted Silent | Horizontal bar marking a silent iota subscript (`ᾳ`, `ῃ`, `ῳ`). |

### Above-Line Marks (Breathings & Gamma-Nasals)

| Pattern | Live Lectio Demo | What You See | Sound | Audio |
| :--- | :--- | :--- | :--- | :--- |
| Rough breathing (`῾`) | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">ὁ</span> · <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">ὥστε</span> | `h` above (Primary Accent) | `/h/` (*h* in **h**ouse) | <button type="button" class="lectio-audio-btn" data-audio-id="c_h" aria-label="Play pronunciation for h" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| Rough rho (`ῥ`) | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">ῥηθείς</span> | `rh` above (Primary Accent) | `/r̥/` (aspirated *rh*, as in **rh**ythm) | <button type="button" class="lectio-audio-btn" data-audio-id="d_rh" aria-label="Play pronunciation for rh" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| Smooth breathing (`᾿`) | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">ἐν</span> · <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">ἀπόληται</span> | Muted slate dot above | `∅` silent (no `/h/`) | — |
| Gamma-nasal `γγ` | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">ἄγγελος</span> | `ng-g` above (Primary Accent) | `/ŋɡ/` (*ng-g* in fi**ng**er) | <button type="button" class="lectio-audio-btn" data-audio-id="d_ng_g" aria-label="Play pronunciation for ng-g" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| Gamma-nasal `γκ` | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">ἀνάγκη</span> | `ng-k` above (Primary Accent) | `/ŋk/` (*nk* in thi**nk**) | <button type="button" class="lectio-audio-btn" data-audio-id="d_ng_k" aria-label="Play pronunciation for ng-k" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| Gamma-nasal `γξ` | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">σάλπιγξ</span> | `ng-ks` above (Primary Accent) | `/ŋks/` (*nks* in sphi**nx**) | <button type="button" class="lectio-audio-btn" data-audio-id="d_ng_ks" aria-label="Play pronunciation for ng-ks" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| Gamma-nasal `γχ` | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">ἔλεγχος</span> | `ng-kh` above (Primary Accent) | `/ŋx/` (*ng* + guttural *kh*, as in Ba**ch**) | <button type="button" class="lectio-audio-btn" data-audio-id="d_ng_kh" aria-label="Play pronunciation for ng-kh" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |

### Below-Line Diphthongs & Diaeresis

| Pattern | Live Lectio Demo | What You See | Sound | Audio |
| :--- | :--- | :--- | :--- | :--- |
| `αι` | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">αἰώνιον</span> | `eye` below (Primary Accent) | `/aɪ/` (*eye* / *i* in **i**sle) | <button type="button" class="lectio-audio-btn" data-audio-id="v_eye" aria-label="Play pronunciation for eye" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| `ει` | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">εἰς</span> | `ay` below (Primary Accent) | `/eː/` (*ay* in s**ay**) | <button type="button" class="lectio-audio-btn" data-audio-id="v_ay" aria-label="Play pronunciation for ay" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| `οι` | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">οἶκος</span> | `oy` below (Primary Accent) | `/ɔɪ/` (*oy* in b**oy**) | <button type="button" class="lectio-audio-btn" data-audio-id="v_oy" aria-label="Play pronunciation for oy" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| `υι` | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">υἱόν</span> | `wee` below (Primary Accent) | `/wiː/` (*wee* in q**uee**n) | <button type="button" class="lectio-audio-btn" data-audio-id="v_wee" aria-label="Play pronunciation for wee" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| `αυ` | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">αὐτόν</span> | `ow` below (Primary Accent) | `/aʊ/` (*ow* in c**ow**) | <button type="button" class="lectio-audio-btn" data-audio-id="v_ow" aria-label="Play pronunciation for ow" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| `ευ` | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">πιστεύων</span> | `eu` below (Primary Accent) | `/ɛʊ/` (*eh-oo* in f**eu**d) | <button type="button" class="lectio-audio-btn" data-audio-id="v_eu" aria-label="Play pronunciation for eu" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| `ηυ` | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">ηὔξησεν</span> | `ay-oo` below (Primary Accent) | `/eːʊ/` (long *ay* gliding to *oo*) | <button type="button" class="lectio-audio-btn" data-audio-id="v_ay_oo" aria-label="Play pronunciation for ay-oo" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| `ου` | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">οὐρανός</span> | `oo` below (Primary Accent) | `/uː/` (*oo* in f**oo**d) | <button type="button" class="lectio-audio-btn" data-audio-id="v_oo" aria-label="Play pronunciation for oo" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| Diaeresis (`¨`) | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">Μωϋσῆς</span> · <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">Ἠσαΐου</span> | Separate vowel cues below (diphthong suppressed) | Two distinct syllables (`oh` + `u`, `a` + `i`) | — |

### Below-Line Vowels

| Pattern | Live Lectio Demo | What You See | Sound | Audio |
| :--- | :--- | :--- | :--- | :--- |
| Alpha (`α`) | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">ἀγάπη</span> | `a` below (Primary Accent) | `/a/` (*a* in f**a**ther) | <button type="button" class="lectio-audio-btn" data-audio-id="v_a" aria-label="Play pronunciation for a" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| Epsilon (`ε`, short) | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">ἐν</span> | `eh` below (Primary Accent) | `/ɛ/` (*e* in b**e**t) | <button type="button" class="lectio-audio-btn" data-audio-id="v_eh" aria-label="Play pronunciation for eh" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| Eta (`η`, long) | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">ζωή</span> | `ay` below (Primary Accent) | `/eː/` (*ay* in s**ay**) | <button type="button" class="lectio-audio-btn" data-audio-id="v_ay" aria-label="Play pronunciation for ay" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| Iota (`ι`) | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">ἵνα</span> | `i` below (Primary Accent) | `/i/` (*i* in mach**i**ne) | <button type="button" class="lectio-audio-btn" data-audio-id="v_i" aria-label="Play pronunciation for i" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| Omicron (`ο`, short) | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">λόγος</span> | `o` below (Primary Accent) | `/o/` (*o* in m**o**re) | <button type="button" class="lectio-audio-btn" data-audio-id="v_o" aria-label="Play pronunciation for o" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| Omega (`ω`, long) | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">ζωή</span> | `oh` below (Primary Accent) | `/oː/` (*o* in g**o**) | <button type="button" class="lectio-audio-btn" data-audio-id="v_oh" aria-label="Play pronunciation for oh" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| Upsilon (`υ`) | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">κύριος</span> | `u` below (Primary Accent) | `/y/` or `/u/` (rounded *u* / *oo* in t**oo**) | <button type="button" class="lectio-audio-btn" data-audio-id="v_u" aria-label="Play pronunciation for u" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| Macron / Breve (`ᾱ ῑ ῡ` / `ᾰ ῐ ῠ`) | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">ᾱ ῑ ῡ</span> · <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">ᾰ ῐ ῠ</span> | `long` / `short` below (Primary Accent) | Explicit vowel quantity in teaching texts | — |

### Silent Subscript & Non-Obvious Consonants

| Pattern | Live Lectio Demo | What You See | Sound | Audio |
| :--- | :--- | :--- | :--- | :--- |
| Iota subscript (`ᾳ`, `ῃ`, `ῳ`) | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">τῇ</span> · <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">καρδίᾳ</span> · <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">ᾧ</span> | Muted slate horizontal bar below (`y = -650`) | `∅` silent grammatical marker | — |
| Zeta (`ζ`) | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">ζωή</span> | `dz` below (Primary Accent) | `/dz/` (*dz* in a**dds**) | <button type="button" class="lectio-audio-btn" data-audio-id="d_dz" aria-label="Play pronunciation for dz" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| Theta (`θ`) | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">θεός</span> | `th` below (Primary Accent) | `/θ/` (*th* in **th**in) | <button type="button" class="lectio-audio-btn" data-audio-id="d_th" aria-label="Play pronunciation for th" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| Xi (`ξ`) | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">δόξα</span> | `ks` below (Primary Accent) | `/ks/` (*x* in bo**x**) | <button type="button" class="lectio-audio-btn" data-audio-id="d_ks" aria-label="Play pronunciation for ks" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| Phi (`φ`) | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">φῶς</span> | `f` below (Primary Accent) | `/f/` (*f* in **f**ish) | <button type="button" class="lectio-audio-btn" data-audio-id="c_f" aria-label="Play pronunciation for f" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| Chi (`χ`) | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">ἔχῃ</span> | `kh` below (Primary Accent) | `/x/` (*ch* in Ba**ch**) | <button type="button" class="lectio-audio-btn" data-audio-id="d_kh" aria-label="Play pronunciation for kh" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |
| Psi (`ψ`) | <span class="lectio-inline-demo" data-lectio-font="greek" lang="el">ψυχή</span> | `ps` below (Primary Accent) | `/ps/` (*ps* in li**ps**) | <button type="button" class="lectio-audio-btn" data-audio-id="d_ps" aria-label="Play pronunciation for ps" aria-pressed="false"><span class="lectio-audio-btn__icon" aria-hidden="true"></span><span class="lectio-audio-btn__label">Play</span></button> |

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

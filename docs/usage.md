# Web Usage

Use **Lectio Latin**, **Lectio Greek**, and **Lectio Hebrew** on any web page with standard CSS—either by linking the hosted stylesheet from GitHub Pages or by self-hosting the `.woff2` font files from GitHub Releases.

For desktop and slide decks (ProPresenter, PowerPoint, and Google Slides), see [Presentation Software](presentations.md).

## Quick Start: Hosted via GitHub Pages (`<link>`)

Add a single `<link>` tag in your document `<head>` to load all three `@font-face` declarations, named `CPAL` v1 palettes, and helper classes with automatic light/dark theme switching:

```html
<link rel="stylesheet" href="https://benwart.github.io/biblical-fonts/assets/fonts/lectio.css">
```

Apply `.lectio-latin`, `.lectio-greek`, or `.lectio-hebrew` to any element containing standard Unicode text:

```html
<!-- Biblical / Ecclesiastical Latin -->
<p class="lectio-latin" lang="la">
  Sic enim Deus diléxit mundum, ut Fílium suum unigénitum daret.
</p>

<!-- Biblical Greek (Koine) -->
<p class="lectio-greek" lang="el">
  Ἐν ἀρχῇ ἦν ὁ λόγος, καὶ ὁ λόγος ἦν πρὸς τὸν θεόν.
</p>

<!-- Biblical Hebrew (Pointed, RTL) -->
<p class="lectio-hebrew" lang="he" dir="rtl">
  בְּרֵאשִׁ֖ית בָּרָ֣א אֱלֹהִ֑ים אֵ֥ת הַשָּׁמַ֖יִם וְאֵ֥ת הָאָֽרֶץ׃
</p>
```

GitHub Pages serves `LectioLatin-Regular.woff2`, `LectioGreek-Regular.woff2`, and `LectioHebrew-Regular.woff2` with `Access-Control-Allow-Origin: *`, so cross-origin embedding works out of the box with no proxy or CORS configuration.

!!! note "Production & High-Traffic Sites"
    Hosted GitHub Pages URLs are ideal for prototypes, blogs, study notes, and personal projects. For high-traffic production applications or strict uptime/caching requirements, [self-host the `.woff2` files from GitHub Releases](#self-hosting-github-releases).

## Manual `@font-face` (Direct GitHub Pages URLs)

If you only need one language or prefer to manage your own CSS rules, declare `@font-face` directly against the hosted `.woff2` files:

```css
@font-face {
  font-family: "Lectio Latin";
  src: url("https://benwart.github.io/biblical-fonts/assets/fonts/LectioLatin-Regular.woff2") format("woff2");
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}

@font-face {
  font-family: "Lectio Greek";
  src: url("https://benwart.github.io/biblical-fonts/assets/fonts/LectioGreek-Regular.woff2") format("woff2");
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}

@font-face {
  font-family: "Lectio Hebrew";
  src: url("https://benwart.github.io/biblical-fonts/assets/fonts/LectioHebrew-Regular.woff2") format("woff2");
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}
```

## Styling & Pronunciation Controls

### Switching Color Palettes (`font-palette`)

Each Lectio font embeds three `CPAL` v1 palettes:

| Palette Index | Theme | Latin & Greek (`lectio.css` name) | Hebrew (`lectio.css` name) |
| :--- | :--- | :--- | :--- |
| **`0`** | Dark backgrounds | `--lectio-latin-dark` / `--lectio-greek-dark` | `--lectio-hebrew-dark` |
| **`1`** | Light backgrounds | `--lectio-latin-light` / `--lectio-greek-light` | `--lectio-hebrew-light` |
| **`2`** | Hints Off (transparent) | `--lectio-latin-off` / `--lectio-greek-off` | `--lectio-hebrew-off` |

`lectio.css` automatically switches `.lectio-latin`, `.lectio-greek`, and `.lectio-hebrew` between the light (`1`) and dark (`0`) palettes using `@media (prefers-color-scheme: dark)`. To force a specific palette (for example, on a custom dark card or a site with a manual theme toggle), override `font-palette`:

```css
.dark-card .lectio-latin {
  font-palette: --lectio-latin-dark;
}

.light-card .lectio-latin {
  font-palette: --lectio-latin-light;
}

.hints-hidden .lectio-latin {
  font-palette: --lectio-latin-off;
}
```

### Customizing Cue Colors (`override-colors`)

Every font uses stable `CPAL` color entry indices, so you can recolor pronunciation cues with CSS `@font-palette-values` and `override-colors` without rebuilding the font:

| Entry Index | Semantic Role | Default Dark (Palette 0) | Default Light (Palette 1) | Applies To |
| :--- | :--- | :--- | :--- | :--- |
| **`0`** | **Primary Accent** | <span class="color-chip color-chip--amber" aria-hidden="true"></span>`#F5A524` | <span class="color-chip color-chip--ochre" aria-hidden="true"></span>`#C8750B` | Latin (all cues & stress bar), Greek (all text cues), Hebrew (contextual rules & `2x`) |
| **`1`** | **Muted Silent** | <span class="color-chip color-chip--slate" aria-hidden="true"></span>`#64748B` | <span class="color-chip color-chip--slate" aria-hidden="true"></span>`#64748B` | Silent `h`, smooth breathing dot, iota subscript bar, silent sheva, quiescent `א` / final `ה` |
| **`2`** | **Secondary Accent** | <span class="color-chip color-chip--sky" aria-hidden="true"></span>`#38BDF8` | <span class="color-chip color-chip--deep-sky" aria-hidden="true"></span>`#0284C7` | **Lectio Hebrew only** (default consonants & *niqqud* vowels) |

```css
@font-palette-values --custom-greek {
  font-family: "Lectio Greek";
  base-palette: 1;
  override-colors:
    0 #0F766E, /* Primary Accent */
    1 #94A3B8; /* Muted Silent */
}

@font-palette-values --custom-hebrew {
  font-family: "Lectio Hebrew";
  base-palette: 1;
  override-colors:
    0 #B45309, /* Primary Accent (contextual disambiguations) */
    1 #94A3B8, /* Muted Silent */
    2 #2563EB; /* Secondary Accent (default consonants & niqqud) */
}

.my-greek {
  font-family: "Lectio Greek", Georgia, serif;
  font-palette: --custom-greek;
}

.my-hebrew {
  font-family: "Lectio Hebrew", "Noto Serif Hebrew", serif;
  font-palette: --custom-hebrew;
}
```

### Toggling Pronunciation Cues (`calt`)

All pronunciation cues are driven by the OpenType `calt` (Contextual Alternates) feature while preserving base glyph advance widths. Turn cues off with zero line reflow:

```css
.cues-off {
  font-feature-settings: "ccmp" 1, "calt" 0;
}
```

Keep `"ccmp" 1` enabled so Greek polytonic decompositions and Hebrew mark compositions continue to shape normally when `calt` is off.

### Recommended `line-height` & RTL Setup

Because pronunciation cues sit in dedicated lanes above and below the baseline, give each language generous line-height so stacked marks never crowd adjacent lines:

| Language | Recommended `line-height` | Direction & Attributes |
| :--- | :--- | :--- |
| **Lectio Latin** | `2.2` | LTR (`lang="la"`) |
| **Lectio Greek** | `2.6` | LTR (`lang="el"` or `lang="grc"`) |
| **Lectio Hebrew** | `2.75` | RTL (`lang="he" dir="rtl"` + `direction: rtl; unicode-bidi: isolate;`) |

```css
.hebrew-passage {
  font-family: "Lectio Hebrew", "Noto Serif Hebrew", serif;
  line-height: 2.75;
  direction: rtl;
  unicode-bidi: isolate;
}
```

## Single-Color (Monochrome) Variants

Each language also ships a pure monochrome variant (**Lectio Latin Mono**, **Lectio Greek Mono**, and **Lectio Hebrew Mono**) where all pronunciation cues are flattened into standard TrueType outlines (`glyf`) with no `COLR` or `CPAL` tables. Every cue inherits the element's `color` property automatically.

`lectio.css` exposes `@font-face` rules and helper classes for all three monochrome families:

```html
<p class="lectio-latin-mono" lang="la">
  Sic enim Deus diléxit mundum, ut Fílium suum unigénitum daret.
</p>
<p class="lectio-greek-mono" lang="el">
  Ἐν ἀρχῇ ἦν ὁ λόγος, καὶ ὁ λόγος ἦν πρὸς τὸν θεόν.
</p>
<p class="lectio-hebrew-mono" lang="he" dir="rtl">
  בְּרֵאשִׁ֖ית בָּרָ֣א אֱלֹהִ֑ים אֵ֥ת הַשָּׁמַ֖יִם וְאֵ֥ת הָאָֽרֶץ׃
</p>
```

For installing and using the monochrome `.ttf` fonts in **ProPresenter**, **PowerPoint**, and **Google Slides**, see the step-by-step [Presentation Software](presentations.md) guide.

## Self-Hosting (GitHub Releases)

1. Download the versioned font archive (`.woff2` for web, `.ttf` for desktop/print) from [GitHub Releases](https://github.com/benwart/biblical-fonts/releases).
2. Copy the `.woff2` files into your project's static assets directory (for example, `static/fonts/`).
3. Point `@font-face` `src` URLs to your own static path (or copy [`lectio.css`](assets/fonts/lectio.css) alongside the `.woff2` files).
4. Include [`LICENSE-OFL.txt`](https://github.com/benwart/biblical-fonts/blob/main/LICENSE-OFL.txt) and each font's bundled upstream `OFL.txt` notice with your redistributed font files, as required by the **SIL Open Font License 1.1**.

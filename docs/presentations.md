# Presentation Software

Use the **single-color (`Mono`) `.ttf` fonts** (**Lectio Latin Mono**, **Lectio Greek Mono**, and **Lectio Hebrew Mono**) in desktop and presentation apps like **ProPresenter** and **PowerPoint**.

Every pronunciation cue is flattened into standard TrueType outlines (`glyf`) with no `COLR`/`CPAL` tables required, so cues automatically inherit whatever text color you pick for your slide theme.

## Color vs. Monochrome Variants

Both variants can be installed side by side without font-name collisions:

| Variant | Font Family Names | Cue Color Behavior | Best For |
| :--- | :--- | :--- | :--- |
| **Monochrome (`Mono`)** | `Lectio Latin Mono`, `Lectio Greek Mono`, `Lectio Hebrew Mono` | Inherits your slide's foreground text color | ProPresenter, PowerPoint, print, monochrome slides, and any app without `COLR` v0 support |
| **Color (`COLR`/`CPAL`)** | `Lectio Latin`, `Lectio Greek`, `Lectio Hebrew` | Uses Palette 0 (dark-background amber/sky) by default | Apps that support `COLR` v0 color fonts on dark slide backgrounds |

## 1. Download & Install the `.ttf` Fonts

Download `lectio-fonts-all.zip` (or the per-language `.zip` archive) from [GitHub Releases](https://github.com/benwart/biblical-fonts/releases) and extract the `.ttf` files:

- `LectioLatinMono-Regular.ttf`
- `LectioGreekMono-Regular.ttf`
- `LectioHebrewMono-Regular.ttf`

*(Optional: also install `LectioLatin-Regular.ttf`, `LectioGreek-Regular.ttf`, and `LectioHebrew-Regular.ttf` if you want the multi-color Palette 0 variants.)*

=== "macOS (Font Book)"

    1. Open **Font Book** (via Spotlight or `/Applications/Font Book.app`).
    2. Drag the extracted `.ttf` files into Font Book (or double-click each `.ttf` file and click **Install Font**).
    3. Restart ProPresenter or PowerPoint so the newly installed font families appear in the font picker.

=== "Windows (Fonts)"

    1. Select the extracted `.ttf` files in File Explorer.
    2. Right-click and choose **Install** (or **Install for all users** if multiple accounts use the presentation machine).
    3. Restart ProPresenter or PowerPoint so the newly installed font families appear in the font picker.

## 2. ProPresenter

1. Open your presentation and select the slide text box (or edit a reusable **Theme** under **More → Theme Editor**).
2. In the **Text** inspector, set the font family to:
   - **`Lectio Latin Mono`** for Biblical / Ecclesiastical Latin
   - **`Lectio Greek Mono`** for Koine Greek
   - **`Lectio Hebrew Mono`** for Pointed Biblical Hebrew
3. Set your **Text Color** to match your slide background (for example, white or off-white on a dark worship background, or dark charcoal on a light slide). All pronunciation cues automatically inherit this color.
4. Set **Line Height** (line spacing) so the pronunciation lanes above and below each line never crowd adjacent lines:

| Language | Font Family | Recommended Line Height | Text Direction |
| :--- | :--- | :--- | :--- |
| **Latin** | `Lectio Latin Mono` | **`2.2`** | Left-to-Right (LTR) |
| **Greek** | `Lectio Greek Mono` | **`2.6`** | Left-to-Right (LTR) |
| **Hebrew** | `Lectio Hebrew Mono` | **`2.75`** | Right-to-Left (RTL) |

5. **For Hebrew slides**, paste pointed Unicode Hebrew text and set text alignment/direction to **Right-to-Left** (and align right or center as appropriate for your theme).
6. **Color vs. Mono note**: If you prefer amber/sky colored cues on a dark worship background and your version of ProPresenter renders `COLR` v0 fonts cleanly on your OS, you can select `Lectio Latin`, `Lectio Greek`, or `Lectio Hebrew` instead—their default Palette 0 is tuned for dark backgrounds. Whenever you need cues to match a custom slide text color (or on systems where `COLR` layers do not render), use the `Mono` variant.

## 3. PowerPoint (macOS & Windows)

1. Select the slide text box containing your Unicode Latin, Greek, or Hebrew text.
2. On the **Home** tab, change the font family to **`Lectio Latin Mono`**, **`Lectio Greek Mono`**, or **`Lectio Hebrew Mono`**.
3. Pick any **Font Color** for your slide theme—the pronunciation cues inherit that foreground color automatically.
4. Increase line spacing so stacked pronunciation cues have room:
   - Open **Home → Line Spacing → Line Spacing Options…**
   - Under **Spacing**, set **Line spacing** to **Multiple** and enter **`2.2`** (Latin), **`2.6`** (Greek), or **`2.75`** (Hebrew).
5. **For Hebrew slides**:
   - **Windows**: Enable Hebrew under **File → Options → Language** if needed, then click **Right-to-Left Text Direction** on the **Home** tab (Paragraph group).
   - **macOS**: Select the text, open **Format → Paragraph** (or right-click → **Paragraph**), and set text direction to **Right-to-Left**.
6. **Sharing `.pptx` decks (Font Embedding)**:
   - **Windows**: Go to **File → Options → Save**, check **Embed fonts in the file**, and choose **Embed all characters** (recommended so OpenType `calt`/`ccmp` cue glyphs travel with the deck).
   - **macOS**: PowerPoint for Mac supports embedding TrueType fonts via **PowerPoint → Preferences → Save → Embed fonts in the file**, though OpenType `calt` shaping can vary across older viewers. If presenting from a machine where you cannot install the `.ttf` fonts, export the slides to **PDF** or **PNG** on the machine that has the fonts installed.

## 4. Google Slides

Google Slides does not support uploading custom `.ttf` fonts. To show Lectio passages in Google Slides:

1. Render the passage in a desktop browser using the hosted [`lectio.css`](usage.md) stylesheet (with `.lectio-latin-mono`, `.lectio-greek-mono`, `.lectio-hebrew-mono`, or the color classes) on a matching or transparent background.
2. Capture a high-DPI PNG screenshot (for example, 2x/Retina scale via browser DevTools node screenshot).
3. Insert the PNG into your Google Slides deck (**Insert → Image → Upload from computer**).

## Web & CSS Usage

For embedding `.woff2` fonts on websites, switching `CPAL` palettes, or using `.lectio-*-mono` CSS classes, see [Web Usage](usage.md).

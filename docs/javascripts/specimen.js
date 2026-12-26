(function () {
  "use strict";

  const PRESETS = {
    john316:
      "Sic enim Deus diléxit mundum, ut Fílium suum unigénitum daret: " +
      "ut omnis qui credit in eum, non péreat, sed hábeat vitam ætérnam.",
    vulgate:
      "In princípio erat Verbum, et Verbum erat apud Deum, et Deus erat Verbum. " +
      "Hoc erat in princípio apud Deum. Ómnia per ipsum facta sunt: et sine ipso " +
      "factum est nihil, quod factum est. In ipso vita erat, et vita erat lux " +
      "hóminum: et lux in ténebris lucet, et ténebræ eam non comprehendérunt.",
    liturgical:
      "Ave, grátia plena, Dóminus tecum. Glória in excélsis Deo, et in terra pax " +
      "homínibus bonæ voluntátis. Agnus Dei, qui tollis peccáta mundi, miserére " +
      "nobis. Ecce non dormitábit neque dórmiet, qui custódit Israël. Descéndit " +
      "de cælis; regína cœli, lætáre; mihi autem adhærere Deo bonum est.",
    exceptions:
      "Amen, amen dico vobis: qui non intrat per óstium in ovíle óvium, fur est " +
      "et latro. Coram totíus pópuli iustítia et quæstióne; Míchaël archángelus, " +
      "prophéta et thrónus. In prīncipiō creāvit Deus caelum et terram.",
    greek_john316:
      "Οὕτως γὰρ ἠγάπησεν ὁ θεὸς τὸν κόσμον, ὥστε τὸν υἱὸν τὸν μονογενῆ ἔδωκεν, " +
      "ἵνα πᾶς ὁ πιστεύων εἰς αὐτὸν μὴ ἀπόληται ἀλλʼ ἔχῃ ζωὴν αἰώνιον.",
    greek_john1:
      "Ἐν ἀρχῇ ἦν ὁ λόγος, καὶ ὁ λόγος ἦν πρὸς τὸν θεόν… οὗτος ἦν ἐν ἀρχῇ… " +
      "καὶ ἐσκήνωσεν ἐν ἡμῖν.",
    greek_probes:
      "ᾄδοντες καὶ ψάλλοντες τῇ καρδίᾳ ὑμῶν τῷ κυρίῳ· ἀνάγκη, ἔλεγχος, σάλπιγξ, " +
      "Μωϋσῆς, υἱός. οὗτος γάρ ἐστιν ὁ ῥηθεὶς διὰ Ἠσαΐου τοῦ προφήτου… ἐν ᾧ εὐδόκησα.",
    hebrew_gen1:
      "בְּרֵאשִׁ֖ית בָּרָ֣א אֱלֹהִ֑ים אֵ֥ת הַשָּׁמַ֖יִם וְאֵ֥ת הָאָֽרֶץ׃",
    hebrew_gen1_2:
      "בְּרֵאשִׁ֖ית בָּרָ֣א אֱלֹהִ֑ים אֵ֥ת הַשָּׁמַ֖יִם וְאֵ֥ת הָאָֽרֶץ׃ " +
      "וְהָאָ֗רֶץ הָיְתָ֥ה תֹ֙הוּ֙ וָבֹ֔הוּ וְחֹ֖שֶׁךְ עַל־פְּנֵ֣י תְה֑וֹם " +
      "וְר֣וּחַ אֱלֹהִ֔ים מְרַחֶ֖פֶת עַל־פְּנֵ֥י הַמָּֽיִם׃",
    hebrew_shema:
      "שְׁמַ֖ע יִשְׂרָאֵ֑ל יְהוָ֥ה אֱלֹהֵ֖ינוּ יְהוָ֥ה ׀ אֶחָֽד׃ " +
      "וְאָ֣הַבְתָּ֔ אֵ֖ת יְהוָ֣ה אֱלֹהֶ֑יךָ בְּכָל־לְבָבְךָ֥ וּבְכָל־נַפְשְׁךָ֖ וּבְכָל־מְאֹדֶֽךָ׃",
    hebrew_prov1:
      "חָכְמָ֥ה וּמוּסָ֖ר אֱוִילִ֣ים בָּֽזוּ׃ זָכְרָה יִשְׁמְרוּ יְדַבְּרוּ",
  };

  const PRESET_REFERENCES = {
    john316: "John 3:16 — Biblia Sacra Vulgata",
    vulgate: "John 1:1–5 — Biblia Sacra Vulgata",
    liturgical: "Liturgical Composite — Ecclesiastical Latin",
    exceptions: "ti Exceptions & Greek Loans — Ecclesiastical Latin",
    greek_john316: "John 3:16 — Greek New Testament (Koine)",
    greek_john1: "John 1:1–2, 14 — Diphthongs, Breathings & Vowels",
    greek_probes: "Eph 5:19 & Matt 3:3, 17 — Gamma-Nasals, Diaeresis & Stacked Diacritics",
    hebrew_gen1: "Genesis 1:1 — Westminster Leningrad Codex",
    hebrew_gen1_2: "Genesis 1:1–2 — Sheva, Begadkefat & Furtive Patah",
    hebrew_shema: "Deuteronomy 6:4–5 — Shema, Shin/Sin & Qamats Qatan",
    hebrew_prov1: "Proverbs 1:7 & Minimal Pairs — Qamats Qatan vs. Meteg",
  };

  function bindSpecimen(root) {
    if (root.dataset.lectioBound === "1") {
      return;
    }
    root.dataset.lectioBound = "1";

    const input = root.querySelector("[data-lectio-input]");
    const referenceEl = root.querySelector("[data-lectio-reference]");
    const paletteSelect = root.querySelector("[data-lectio-palette-select]");
    const paletteButtons = Array.from(root.querySelectorAll("[data-lectio-palette-btn]"));
    const caltToggle = root.querySelector("[data-lectio-calt-toggle]");
    const sizeRange = root.querySelector("[data-lectio-size-range]");
    const sizeValue = root.querySelector("[data-lectio-size-value]");
    const presetButtons = Array.from(root.querySelectorAll("[data-lectio-preset]"));

    if (!input) {
      return;
    }

    function setPalette(value) {
      root.dataset.lectioPalette = value;
      if (paletteSelect && paletteSelect.value !== value) {
        paletteSelect.value = value;
      }
      for (const btn of paletteButtons) {
        btn.setAttribute(
          "aria-pressed",
          btn.dataset.lectioPaletteBtn === value ? "true" : "false"
        );
      }
    }

    function selectPreset(key) {
      if (!Object.prototype.hasOwnProperty.call(PRESETS, key)) {
        return;
      }
      input.value = PRESETS[key];
      input.dispatchEvent(new Event("input", { bubbles: true }));
      if (referenceEl && Object.prototype.hasOwnProperty.call(PRESET_REFERENCES, key)) {
        referenceEl.textContent = PRESET_REFERENCES[key];
      }
      for (const btn of presetButtons) {
        btn.setAttribute("aria-pressed", btn.dataset.lectioPreset === key ? "true" : "false");
      }
    }

    for (const btn of presetButtons) {
      btn.addEventListener("click", function () {
        selectPreset(btn.dataset.lectioPreset);
      });
    }

    input.addEventListener("input", function () {
      for (const btn of presetButtons) {
        const key = btn.dataset.lectioPreset;
        const matches =
          Object.prototype.hasOwnProperty.call(PRESETS, key) && input.value === PRESETS[key];
        btn.setAttribute("aria-pressed", matches ? "true" : "false");
      }
    });

    for (const btn of paletteButtons) {
      btn.addEventListener("click", function () {
        setPalette(btn.dataset.lectioPaletteBtn);
      });
    }

    if (paletteSelect) {
      paletteSelect.addEventListener("change", function () {
        setPalette(paletteSelect.value);
      });
    }

    if (caltToggle) {
      caltToggle.addEventListener("change", function () {
        root.dataset.lectioCalt = caltToggle.checked ? "on" : "off";
      });
    }

    if (sizeRange) {
      const updateSize = function () {
        const px = sizeRange.value + "px";
        root.style.setProperty("--lectio-font-size", px);
        if (sizeValue) {
          sizeValue.textContent = px;
        }
      };
      updateSize();
      sizeRange.addEventListener("input", updateSize);
    }
  }

  function initSpecimens() {
    const roots = document.querySelectorAll("[data-lectio-specimen]");
    for (const root of roots) {
      bindSpecimen(root);
    }
  }

  if (window.document$ && typeof window.document$.subscribe === "function") {
    window.document$.subscribe(initSpecimens);
  } else if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initSpecimens);
  } else {
    initSpecimens();
  }
})();

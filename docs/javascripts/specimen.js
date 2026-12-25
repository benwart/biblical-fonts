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
  };

  const PRESET_REFERENCES = {
    john316: "John 3:16 — Biblia Sacra Vulgata",
    vulgate: "John 1:1–5 — Biblia Sacra Vulgata",
    liturgical: "Liturgical Composite — Ecclesiastical Latin",
    exceptions: "ti Exceptions & Greek Loans — Ecclesiastical Latin",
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

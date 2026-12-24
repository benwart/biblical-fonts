(function () {
  "use strict";

  const PRESETS = {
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

  function bindSpecimen(root) {
    if (root.dataset.lectioBound === "1") {
      return;
    }
    root.dataset.lectioBound = "1";

    const input = root.querySelector("[data-lectio-input]");
    const paletteSelect = root.querySelector("[data-lectio-palette-select]");
    const caltToggle = root.querySelector("[data-lectio-calt-toggle]");
    const sizeRange = root.querySelector("[data-lectio-size-range]");
    const sizeValue = root.querySelector("[data-lectio-size-value]");
    const presetButtons = Array.from(root.querySelectorAll("[data-lectio-preset]"));

    if (!input) {
      return;
    }

    function selectPreset(key) {
      if (!Object.prototype.hasOwnProperty.call(PRESETS, key)) {
        return;
      }
      input.value = PRESETS[key];
      for (const btn of presetButtons) {
        btn.setAttribute("aria-pressed", btn.dataset.lectioPreset === key ? "true" : "false");
      }
    }

    for (const btn of presetButtons) {
      btn.addEventListener("click", function () {
        selectPreset(btn.dataset.lectioPreset);
      });
    }

    if (paletteSelect) {
      paletteSelect.addEventListener("change", function () {
        root.dataset.lectioPalette = paletteSelect.value;
      });
    }

    if (caltToggle) {
      caltToggle.addEventListener("change", function () {
        root.dataset.lectioCalt = caltToggle.checked ? "on" : "off";
      });
    }

    if (sizeRange) {
      sizeRange.addEventListener("input", function () {
        const px = sizeRange.value + "px";
        root.style.setProperty("--lectio-font-size", px);
        if (sizeValue) {
          sizeValue.textContent = px;
        }
      });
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

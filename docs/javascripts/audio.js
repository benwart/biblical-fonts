(function () {
  "use strict";

  const ALLOWED_AUDIO_IDS = new Set([
    // 16 Vowel & Diphthong clips
    "v_a",
    "v_e",
    "v_eh",
    "v_ay",
    "v_i",
    "v_ee",
    "v_o",
    "v_oh",
    "v_u",
    "v_oo",
    "v_eye",
    "v_oy",
    "v_ow",
    "v_eu",
    "v_ay_oo",
    "v_wee",
    // 16 Simple Consonant clips
    "c_b",
    "c_d",
    "c_f",
    "c_g",
    "c_h",
    "c_k",
    "c_l",
    "c_m",
    "c_n",
    "c_p",
    "c_r",
    "c_s",
    "c_t",
    "c_v",
    "c_y",
    "c_z",
    // 18 Digraph / Cluster clips
    "d_ch",
    "d_tch",
    "d_j",
    "d_sh",
    "d_ksh",
    "d_ny",
    "d_ts",
    "d_dz",
    "d_th",
    "d_kh",
    "d_ks",
    "d_ps",
    "d_rh",
    "d_ng_g",
    "d_ng_k",
    "d_ng_ks",
    "d_ng_kh",
    "d_glottal",
    // 3 Modifier / Mark clips
    "m_2x",
    "m_furtive_patah",
    "m_stress",
    // 3 Biblical Phrase clips
    "p_latin_john316",
    "p_greek_john1",
    "p_hebrew_gen1",
  ]);

  if (window.__lectioAudioBound) {
    return;
  }
  window.__lectioAudioBound = true;

  let activeAudio = null;
  let activeButton = null;

  function resolveAudioUrl(clipId) {
    const iconLink = document.querySelector('link[rel="icon"]');
    const audioBase = iconLink
      ? new URL("../audio/", iconLink.href)
      : new URL("assets/audio/", window.location.href);
    return new URL(clipId + ".m4a", audioBase).href;
  }

  function setButtonState(button, playing) {
    if (!button) {
      return;
    }
    button.dataset.audioState = playing ? "playing" : "idle";
    button.setAttribute("aria-pressed", playing ? "true" : "false");
    const label = button.querySelector(".lectio-audio-btn__label");
    if (label) {
      label.textContent = playing ? "Stop" : "Play";
    }
  }

  function stopActive() {
    if (activeAudio) {
      activeAudio.pause();
      activeAudio.currentTime = 0;
      activeAudio = null;
    }
    if (activeButton) {
      setButtonState(activeButton, false);
      activeButton = null;
    }
  }

  function handleClick(event) {
    const target = event.target;
    if (!(target instanceof Element)) {
      return;
    }
    const button = target.closest("[data-audio-id]");
    if (!button) {
      return;
    }

    const clipId = button.dataset.audioId;
    if (!clipId || !ALLOWED_AUDIO_IDS.has(clipId)) {
      return;
    }

    if (activeButton === button && activeAudio) {
      stopActive();
      return;
    }

    stopActive();
    window.dispatchEvent(
      new CustomEvent("lectio:audio-start", { detail: { source: "clip" } })
    );

    const audio = new Audio(resolveAudioUrl(clipId));
    activeAudio = audio;
    activeButton = button;
    setButtonState(button, true);

    const onFinish = function () {
      if (activeAudio === audio) {
        activeAudio = null;
      }
      if (activeButton === button) {
        setButtonState(button, false);
        activeButton = null;
      }
    };

    audio.addEventListener("ended", onFinish, { once: true });
    audio.addEventListener("error", onFinish, { once: true });

    const playPromise = audio.play();
    if (playPromise && typeof playPromise.catch === "function") {
      playPromise.catch(onFinish);
    }
  }

  document.addEventListener("click", handleClick);

  window.addEventListener("lectio:audio-start", function (event) {
    const detail = event && event.detail ? event.detail : null;
    if (!detail || detail.source !== "clip") {
      stopActive();
    }
  });

  if (window.document$ && typeof window.document$.subscribe === "function") {
    window.document$.subscribe(stopActive);
  }
})();

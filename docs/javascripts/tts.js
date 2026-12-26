(function () {
  "use strict";

  if (window.__lectioTtsBound) {
    return;
  }
  window.__lectioTtsBound = true;

  const SCRIPT_SRC =
    document.currentScript && document.currentScript.src
      ? document.currentScript.src
      : null;

  const WPM_NORMAL = 145;
  const WPM_SLOW = 105;

  let worker = null;
  let workerLoaded = false;
  let audioCtx = null;
  let activeSource = null;
  let activeButton = null;
  let activeStatus = null;
  let activeRequestId = 0;
  let nextRequestId = 1;
  const pendingRequests = new Map();

  function isSupported() {
    return (
      typeof WebAssembly !== "undefined" &&
      typeof Worker === "function" &&
      (typeof window.AudioContext === "function" ||
        typeof window.webkitAudioContext === "function")
    );
  }

  function resolveWorkerUrl() {
    const iconLink = document.querySelector('link[rel="icon"]');
    if (iconLink && iconLink.href) {
      return new URL("../../javascripts/tts-worker.js", iconLink.href).href;
    }
    if (SCRIPT_SRC) {
      return new URL("tts-worker.js", SCRIPT_SRC).href;
    }
    return new URL("javascripts/tts-worker.js", window.location.href).href;
  }

  function getAudioContext() {
    if (!audioCtx) {
      const Ctor = window.AudioContext || window.webkitAudioContext;
      audioCtx = new Ctor();
    }
    return audioCtx;
  }

  function getWorker() {
    if (!worker) {
      worker = new Worker(resolveWorkerUrl(), { type: "module" });
      worker.addEventListener("message", handleWorkerMessage);
      worker.addEventListener("error", handleWorkerError);
    }
    return worker;
  }

  function handleWorkerMessage(event) {
    const msg = event.data || {};
    const entry = pendingRequests.get(msg.id);
    if (!entry) {
      return;
    }
    pendingRequests.delete(msg.id);
    if (msg.ok && msg.wav instanceof ArrayBuffer) {
      workerLoaded = true;
      entry.resolve(msg.wav);
    } else {
      entry.reject(new Error(msg.error || "Voice synthesis failed"));
    }
  }

  function handleWorkerError(event) {
    const message =
      event && event.message ? event.message : "Voice engine failed to load";
    const err = new Error(message);
    for (const entry of pendingRequests.values()) {
      entry.reject(err);
    }
    pendingRequests.clear();
    if (worker) {
      worker.terminate();
      worker = null;
      workerLoaded = false;
    }
  }

  function requestSynthesis(text, voice, wpm) {
    return new Promise(function (resolve, reject) {
      const id = nextRequestId++;
      pendingRequests.set(id, { resolve: resolve, reject: reject });
      try {
        getWorker().postMessage({ id: id, text: text, voice: voice, wpm: wpm });
      } catch (err) {
        pendingRequests.delete(id);
        reject(err);
      }
    });
  }

  function setStatus(statusEl, message) {
    if (statusEl) {
      statusEl.textContent = message || "";
    }
  }

  function setButtonState(button, state) {
    if (!button) {
      return;
    }
    button.dataset.audioState = state;
    const label = button.querySelector(".lectio-audio-btn__label");
    if (state === "loading") {
      button.disabled = true;
      button.setAttribute("aria-pressed", "false");
      if (label) {
        label.textContent = "Loading\u2026";
      }
    } else if (state === "playing") {
      button.disabled = false;
      button.setAttribute("aria-pressed", "true");
      if (label) {
        label.textContent = "Stop";
      }
    } else {
      button.disabled = false;
      button.setAttribute("aria-pressed", "false");
      if (label) {
        label.textContent = "Listen";
      }
    }
  }

  function stopActive(clearStatus) {
    activeRequestId++;
    if (activeSource) {
      try {
        activeSource.onended = null;
        activeSource.stop();
      } catch (_err) {
        // Ignore if already stopped
      }
      try {
        activeSource.disconnect();
      } catch (_err) {
        // Ignore disconnect errors
      }
      activeSource = null;
    }
    if (activeButton) {
      setButtonState(activeButton, "idle");
      activeButton = null;
    }
    if (activeStatus && clearStatus) {
      setStatus(activeStatus, "");
    }
    activeStatus = null;
  }

  function dispatchAudioStart() {
    window.dispatchEvent(
      new CustomEvent("lectio:audio-start", { detail: { source: "tts" } })
    );
  }

  function getSelectedWpm(rateBtn) {
    if (rateBtn && rateBtn.dataset.rate === "0.7") {
      return WPM_SLOW;
    }
    return WPM_NORMAL;
  }

  function bindSpecimenTts(root) {
    if (root.dataset.lectioTtsBound === "1") {
      return;
    }
    const input = root.querySelector("[data-lectio-input]");
    const playBtn = root.querySelector("[data-lectio-tts-play]");
    if (!input || !playBtn) {
      return;
    }
    root.dataset.lectioTtsBound = "1";

    const rateBtn = root.querySelector("[data-lectio-tts-rate]");
    const statusEl = root.querySelector("[data-lectio-tts-status]");

    if (!isSupported()) {
      playBtn.disabled = true;
      playBtn.dataset.audioState = "idle";
      if (rateBtn) {
        rateBtn.disabled = true;
      }
      setStatus(statusEl, "Audio synthesis unavailable in this browser");
      return;
    }

    if (rateBtn) {
      rateBtn.addEventListener("click", function () {
        const nextSlow = rateBtn.dataset.rate !== "0.7";
        rateBtn.dataset.rate = nextSlow ? "0.7" : "1.0";
        rateBtn.textContent = nextSlow ? "0.7x" : "1.0x";
        rateBtn.setAttribute("aria-pressed", nextSlow ? "true" : "false");
      });
    }

    playBtn.addEventListener("click", async function () {
      const preprocessor = window.LectioTtsPreprocess;
      if (!preprocessor || typeof preprocessor.prepareTtsInput !== "function") {
        setStatus(statusEl, "Voice engine unavailable");
        playBtn.disabled = true;
        return;
      }

      if (activeButton === playBtn && activeSource) {
        stopActive(true);
        return;
      }

      const lang = root.dataset.lectioFont || "latin";
      const prepared = preprocessor.prepareTtsInput(input.value, lang);
      if (prepared.empty) {
        setStatus(statusEl, "Enter text to listen");
        return;
      }

      stopActive(true);
      dispatchAudioStart();

      const requestToken = ++activeRequestId;
      activeButton = playBtn;
      activeStatus = statusEl;

      setButtonState(playBtn, "loading");
      setStatus(
        statusEl,
        workerLoaded ? "Synthesizing\u2026" : "Loading voice engine\u2026"
      );

      let ctx;
      try {
        ctx = getAudioContext();
        if (ctx.state === "suspended" && typeof ctx.resume === "function") {
          await ctx.resume();
        }
      } catch (_err) {
        if (requestToken === activeRequestId) {
          stopActive(false);
          setStatus(statusEl, "Audio playback blocked by browser");
        }
        return;
      }

      let wavBuffer;
      try {
        wavBuffer = await requestSynthesis(
          prepared.text,
          prepared.voice,
          getSelectedWpm(rateBtn)
        );
      } catch (_err) {
        if (requestToken === activeRequestId) {
          stopActive(false);
          setStatus(statusEl, "Voice engine unavailable");
        }
        return;
      }

      if (requestToken !== activeRequestId) {
        return;
      }

      let audioBuffer;
      try {
        audioBuffer = await ctx.decodeAudioData(wavBuffer);
      } catch (_err) {
        if (requestToken === activeRequestId) {
          stopActive(false);
          setStatus(statusEl, "Voice engine unavailable");
        }
        return;
      }

      if (requestToken !== activeRequestId) {
        return;
      }

      const source = ctx.createBufferSource();
      source.buffer = audioBuffer;
      source.connect(ctx.destination);
      activeSource = source;

      setButtonState(playBtn, "playing");
      setStatus(
        statusEl,
        prepared.truncated ? "Playing first 1,000 characters" : ""
      );

      source.onended = function () {
        if (activeSource === source) {
          activeSource = null;
        }
        if (activeButton === playBtn) {
          setButtonState(playBtn, "idle");
          activeButton = null;
        }
        if (activeStatus === statusEl) {
          setStatus(statusEl, "");
          activeStatus = null;
        }
      };

      source.start(0);
    });
  }

  function initTts() {
    stopActive(true);
    const roots = document.querySelectorAll("[data-lectio-specimen]");
    for (const root of roots) {
      bindSpecimenTts(root);
    }
  }

  window.addEventListener("lectio:audio-start", function (event) {
    const detail = event && event.detail ? event.detail : null;
    if (!detail || detail.source !== "tts") {
      stopActive(true);
    }
  });

  window.addEventListener("pagehide", function () {
    stopActive(true);
  });

  if (window.document$ && typeof window.document$.subscribe === "function") {
    window.document$.subscribe(initTts);
  } else if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initTts);
  } else {
    initTts();
  }
})();

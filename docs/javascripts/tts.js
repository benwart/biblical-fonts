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

  const LENGTH_SCALE_NORMAL = 1.0;
  const LENGTH_SCALE_SLOW = 1.35;

  let worker = null;
  let audioCtx = null;
  let activeSource = null;
  let activeButton = null;
  let activeStatus = null;
  let activeRequestId = 0;
  let activeWorkerRequestId = null;
  let nextRequestId = 1;
  const pendingRequests = new Map();

  let modalRefs = null;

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

  function formatMegabytes(bytes) {
    const mb = bytes / (1024 * 1024);
    return mb.toFixed(1) + " MB";
  }

  function ensureDownloadModal() {
    if (modalRefs && modalRefs.dialog && modalRefs.dialog.isConnected) {
      return modalRefs;
    }

    const dialog = document.createElement("dialog");
    dialog.className = "lectio-tts-modal";
    dialog.id = "lectio-tts-download-dialog";
    dialog.setAttribute("aria-labelledby", "lectio-tts-modal-title");
    dialog.setAttribute("aria-describedby", "lectio-tts-modal-desc");

    const title = document.createElement("h3");
    title.className = "lectio-tts-modal__title";
    title.id = "lectio-tts-modal-title";
    title.textContent = "Downloading voice model";

    const desc = document.createElement("p");
    desc.className = "lectio-tts-modal__desc";
    desc.id = "lectio-tts-modal-desc";
    desc.textContent = "Cached in your browser for future visits.";

    const progress = document.createElement("progress");
    progress.className = "lectio-tts-modal__progress";
    progress.max = 100;
    progress.value = 0;

    const meta = document.createElement("div");
    meta.className = "lectio-tts-modal__meta";
    meta.setAttribute("aria-live", "polite");
    meta.textContent = "0% \u2014 0.0 MB / 0.0 MB";

    const footer = document.createElement("div");
    footer.className = "lectio-tts-modal__footer";

    const cancelBtn = document.createElement("button");
    cancelBtn.type = "button";
    cancelBtn.className = "lectio-audio-btn lectio-tts-modal__cancel";
    cancelBtn.textContent = "Cancel";

    footer.appendChild(cancelBtn);
    dialog.appendChild(title);
    dialog.appendChild(desc);
    dialog.appendChild(progress);
    dialog.appendChild(meta);
    dialog.appendChild(footer);
    document.body.appendChild(dialog);

    cancelBtn.addEventListener("click", function () {
      cancelActiveDownload("Download cancelled");
    });

    dialog.addEventListener("cancel", function (event) {
      event.preventDefault();
      cancelActiveDownload("Download cancelled");
    });

    modalRefs = {
      dialog: dialog,
      title: title,
      desc: desc,
      progress: progress,
      meta: meta,
      cancelBtn: cancelBtn,
    };
    return modalRefs;
  }

  function openDownloadModal(label, totalBytes) {
    const refs = ensureDownloadModal();
    refs.title.textContent = "Downloading voice model";
    refs.desc.textContent =
      (label || "Neural voice") +
      " \u2014 cached in your browser for future visits.";
    refs.progress.max = 100;
    refs.progress.value = 0;
    const totalText =
      totalBytes && totalBytes > 0 ? formatMegabytes(totalBytes) : "\u2026";
    refs.meta.textContent = "0% \u2014 0.0 MB / " + totalText;

    if (!refs.dialog.open) {
      if (typeof refs.dialog.showModal === "function") {
        refs.dialog.showModal();
      } else {
        refs.dialog.setAttribute("open", "");
      }
    }
  }

  function updateDownloadModal(loadedBytes, totalBytes) {
    if (!modalRefs || !modalRefs.dialog.open) {
      return;
    }
    const safeTotal =
      totalBytes && totalBytes > 0 ? totalBytes : Math.max(loadedBytes || 0, 1);
    const pct = Math.max(
      0,
      Math.min(100, Math.round(((loadedBytes || 0) / safeTotal) * 100))
    );
    modalRefs.progress.value = pct;
    modalRefs.meta.textContent =
      pct +
      "% \u2014 " +
      formatMegabytes(loadedBytes || 0) +
      " / " +
      formatMegabytes(safeTotal);
  }

  function closeDownloadModal() {
    if (!modalRefs || !modalRefs.dialog) {
      return;
    }
    if (modalRefs.dialog.open) {
      if (typeof modalRefs.dialog.close === "function") {
        modalRefs.dialog.close();
      } else {
        modalRefs.dialog.removeAttribute("open");
      }
    }
  }

  function cancelWorkerRequest(workerReqId) {
    if (worker && workerReqId != null) {
      try {
        worker.postMessage({ type: "cancel", id: workerReqId });
      } catch (_err) {
        // Ignore postMessage errors during teardown
      }
    }
    if (workerReqId != null) {
      const entry = pendingRequests.get(workerReqId);
      if (entry) {
        pendingRequests.delete(workerReqId);
        const err = new Error("Download cancelled");
        err.name = "AbortError";
        entry.reject(err);
      }
    }
  }

  function cancelActiveDownload(statusMessage) {
    const reqId = activeWorkerRequestId;
    const statusEl = activeStatus;
    closeDownloadModal();
    cancelWorkerRequest(reqId);
    stopActive(false);
    if (statusEl && statusMessage) {
      setStatus(statusEl, statusMessage);
    }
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

    if (msg.type === "download-start") {
      if (entry && msg.id === activeWorkerRequestId) {
        openDownloadModal(msg.label, msg.totalBytes);
      }
      return;
    }

    if (msg.type === "download-progress") {
      if (entry && msg.id === activeWorkerRequestId) {
        updateDownloadModal(msg.loadedBytes, msg.totalBytes);
      }
      return;
    }

    if (msg.type === "synthesizing") {
      if (entry && msg.id === activeWorkerRequestId) {
        closeDownloadModal();
        setStatus(activeStatus, "Synthesizing\u2026");
      }
      return;
    }

    if (msg.type === "result") {
      if (!entry) {
        return;
      }
      pendingRequests.delete(msg.id);
      if (msg.id === activeWorkerRequestId) {
        activeWorkerRequestId = null;
        closeDownloadModal();
      }
      if (msg.ok && msg.pcm instanceof ArrayBuffer) {
        entry.resolve({
          pcm: new Float32Array(msg.pcm),
          sampleRate: msg.sampleRate || 22050,
        });
      } else if (msg.cancelled) {
        const err = new Error("Download cancelled");
        err.name = "AbortError";
        entry.reject(err);
      } else {
        entry.reject(new Error(msg.error || "Voice synthesis failed"));
      }
    }
  }

  function handleWorkerError(event) {
    closeDownloadModal();
    const message =
      event && event.message ? event.message : "Voice engine failed to load";
    const err = new Error(message);
    for (const entry of pendingRequests.values()) {
      entry.reject(err);
    }
    pendingRequests.clear();
    activeWorkerRequestId = null;
    if (worker) {
      worker.terminate();
      worker = null;
    }
  }

  function requestSynthesis(lang, chunks, lengthScale) {
    return new Promise(function (resolve, reject) {
      const id = nextRequestId++;
      activeWorkerRequestId = id;
      pendingRequests.set(id, { resolve: resolve, reject: reject });
      try {
        getWorker().postMessage({
          type: "synthesize",
          id: id,
          lang: lang,
          chunks: chunks,
          lengthScale: lengthScale,
        });
      } catch (err) {
        pendingRequests.delete(id);
        if (activeWorkerRequestId === id) {
          activeWorkerRequestId = null;
        }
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
    closeDownloadModal();
    if (activeWorkerRequestId != null) {
      const reqId = activeWorkerRequestId;
      activeWorkerRequestId = null;
      cancelWorkerRequest(reqId);
    }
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

  function getSelectedLengthScale(rateBtn) {
    if (rateBtn && rateBtn.dataset.rate === "0.7") {
      return LENGTH_SCALE_SLOW;
    }
    return LENGTH_SCALE_NORMAL;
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
      const phonemizer = window.LectioTtsPhonemizer;
      if (!phonemizer || typeof phonemizer.prepareTtsInput !== "function") {
        setStatus(statusEl, "Voice engine unavailable");
        playBtn.disabled = true;
        return;
      }

      if (activeButton === playBtn && activeSource) {
        stopActive(true);
        return;
      }

      const lang = root.dataset.lectioFont || "latin";
      const prepared = phonemizer.prepareTtsInput(input.value, lang);
      if (prepared.empty) {
        setStatus(statusEl, "Enter text to listen");
        return;
      }

      const chunks =
        typeof phonemizer.splitSentences === "function"
          ? phonemizer.splitSentences(prepared.ipa)
          : [prepared.ipa];
      if (chunks.length === 0) {
        setStatus(statusEl, "Enter text to listen");
        return;
      }

      stopActive(true);
      dispatchAudioStart();

      const requestToken = ++activeRequestId;
      activeButton = playBtn;
      activeStatus = statusEl;

      setButtonState(playBtn, "loading");
      setStatus(statusEl, "Synthesizing\u2026");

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

      let synthResult;
      try {
        synthResult = await requestSynthesis(
          prepared.lang,
          chunks,
          getSelectedLengthScale(rateBtn)
        );
      } catch (err) {
        if (requestToken === activeRequestId) {
          stopActive(false);
          if (err && err.name === "AbortError") {
            setStatus(statusEl, "Download cancelled");
          } else {
            setStatus(statusEl, "Voice engine unavailable");
          }
        }
        return;
      }

      if (requestToken !== activeRequestId) {
        return;
      }

      let audioBuffer;
      try {
        const pcm = synthResult.pcm;
        const sampleRate = synthResult.sampleRate;
        audioBuffer = ctx.createBuffer(1, pcm.length, sampleRate);
        audioBuffer.copyToChannel(pcm, 0);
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

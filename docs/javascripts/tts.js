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

  const SPEED_STOPS = Object.freeze([
    Object.freeze({ label: "0.5x", lengthScale: 2.0 }),
    Object.freeze({ label: "0.75x", lengthScale: 1.333 }),
    Object.freeze({ label: "1x", lengthScale: 1.0 }),
    Object.freeze({ label: "1.5x", lengthScale: 0.667 }),
  ]);
  const DEFAULT_SPEED_INDEX = 2;

  let worker = null;
  let audioCtx = null;
  let activeSource = null;
  let activeRoot = null;
  let activeButton = null;
  let activeStatus = null;
  let activeInput = null;
  let activePreview = null;
  let activeWordSpans = [];
  let activeTimings = [];
  let activeWordIndex = -1;
  let activeRafId = null;
  let playbackStartTime = 0;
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
    footer.className = "lectio-tts-modal__actions";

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
        setStatus(activeStatus, "");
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
        setStatus(activeStatus, "Synthesizing...");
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
          timings: Array.isArray(msg.timings) ? msg.timings : [],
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
        label.textContent = "Listen";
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

  function clearActiveMarker() {
    if (activeRafId !== null && typeof window.cancelAnimationFrame === "function") {
      window.cancelAnimationFrame(activeRafId);
    }
    activeRafId = null;

    if (activeWordIndex >= 0 && activeWordSpans[activeWordIndex]) {
      activeWordSpans[activeWordIndex].classList.remove("lectio-tts-word--active");
      activeWordSpans[activeWordIndex].removeAttribute("aria-current");
    }

    if (activePreview) {
      activePreview.replaceChildren();
      activePreview.hidden = true;
      activePreview.style.minHeight = "";
    }
    if (activeInput) {
      activeInput.hidden = false;
    }

    activePreview = null;
    activeInput = null;
    activeWordSpans = [];
    activeTimings = [];
    activeWordIndex = -1;
    playbackStartTime = 0;
  }

  function ensurePreviewElement(root, input) {
    let preview = root.querySelector("[data-lectio-tts-preview]");
    if (!preview) {
      preview = document.createElement("div");
      preview.className = "lectio-specimen__input lectio-tts-preview";
      preview.setAttribute("data-lectio-tts-preview", "");
      preview.hidden = true;
      preview.addEventListener("pointerdown", function () {
        if (activeRoot === root) {
          stopActive(true);
          input.focus();
        }
      });
      if (input.parentNode) {
        input.parentNode.insertBefore(preview, input.nextSibling);
      }
    }

    const langAttr = input.getAttribute("lang");
    if (langAttr) {
      preview.setAttribute("lang", langAttr);
    } else {
      preview.removeAttribute("lang");
    }

    const dirAttr = input.getAttribute("dir");
    if (dirAttr) {
      preview.setAttribute("dir", dirAttr);
    } else {
      preview.removeAttribute("dir");
    }

    const ariaLabel = input.getAttribute("aria-label");
    if (ariaLabel) {
      preview.setAttribute("aria-label", ariaLabel);
    }

    return preview;
  }

  function renderSpokenPreview(root, input, rawText, timings) {
    clearActiveMarker();
    if (!Array.isArray(timings) || timings.length === 0) {
      return false;
    }

    const preview = ensurePreviewElement(root, input);
    const fragment = document.createDocumentFragment();
    const spans = [];
    let cursor = 0;

    for (let i = 0; i < timings.length; i++) {
      const item = timings[i];
      const start = Math.max(cursor, Math.min(rawText.length, item.start));
      const end = Math.max(start, Math.min(rawText.length, item.end));

      if (start > cursor) {
        fragment.appendChild(document.createTextNode(rawText.slice(cursor, start)));
      }

      const span = document.createElement("span");
      span.className = "lectio-tts-word";
      span.dataset.wordIndex = String(i);
      span.textContent = rawText.slice(start, end);
      fragment.appendChild(span);
      spans.push(span);
      cursor = end;
    }

    if (cursor < rawText.length) {
      fragment.appendChild(document.createTextNode(rawText.slice(cursor)));
    }

    const rect = input.getBoundingClientRect();
    if (rect && rect.height > 0) {
      preview.style.minHeight = rect.height + "px";
    }

    preview.replaceChildren(fragment);
    input.hidden = true;
    preview.hidden = false;

    activeInput = input;
    activePreview = preview;
    activeWordSpans = spans;
    activeTimings = timings;
    activeWordIndex = -1;
    return true;
  }

  function findActiveWordIndex(timings, elapsedSec) {
    for (let i = 0; i < timings.length; i++) {
      const item = timings[i];
      if (elapsedSec >= item.startSec && elapsedSec < item.endSec) {
        return i;
      }
    }
    return -1;
  }

  function startMarkerLoop(ctx) {
    playbackStartTime = ctx.currentTime;

    function tick() {
      if (!activeSource || !activePreview || !audioCtx) {
        activeRafId = null;
        return;
      }
      const elapsed = Math.max(0, audioCtx.currentTime - playbackStartTime);
      const nextIndex = findActiveWordIndex(activeTimings, elapsed);

      if (nextIndex !== activeWordIndex) {
        if (activeWordIndex >= 0 && activeWordSpans[activeWordIndex]) {
          activeWordSpans[activeWordIndex].classList.remove("lectio-tts-word--active");
          activeWordSpans[activeWordIndex].removeAttribute("aria-current");
        }
        if (nextIndex >= 0 && activeWordSpans[nextIndex]) {
          activeWordSpans[nextIndex].classList.add("lectio-tts-word--active");
          activeWordSpans[nextIndex].setAttribute("aria-current", "true");
        }
        activeWordIndex = nextIndex;
      }

      if (typeof window.requestAnimationFrame === "function") {
        activeRafId = window.requestAnimationFrame(tick);
      }
    }

    tick();
  }

  function stopActive(clearStatus) {
    activeRequestId++;
    closeDownloadModal();
    clearActiveMarker();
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
    activeRoot = null;
  }

  function dispatchAudioStart() {
    window.dispatchEvent(
      new CustomEvent("lectio:audio-start", { detail: { source: "tts" } })
    );
  }

  function getSpeedStop(rateInput) {
    if (!rateInput) {
      return SPEED_STOPS[DEFAULT_SPEED_INDEX];
    }
    const parsed = Number.parseInt(rateInput.value, 10);
    const idx = Number.isInteger(parsed)
      ? Math.max(0, Math.min(SPEED_STOPS.length - 1, parsed))
      : DEFAULT_SPEED_INDEX;
    return SPEED_STOPS[idx];
  }

  function getSelectedLengthScale(rateInput) {
    return getSpeedStop(rateInput).lengthScale;
  }

  function syncRateDisplay(rateInput, rateValueEl) {
    if (!rateInput) {
      return;
    }
    const stop = getSpeedStop(rateInput);
    rateInput.setAttribute("aria-valuetext", stop.label);
    if (rateValueEl) {
      rateValueEl.textContent = stop.label;
    }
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

    const rateInput = root.querySelector("[data-lectio-tts-rate]");
    const rateValueEl = root.querySelector("[data-lectio-tts-rate-value]");
    const statusEl = root.querySelector("[data-lectio-tts-status]");

    if (!isSupported()) {
      playBtn.disabled = true;
      playBtn.dataset.audioState = "idle";
      if (rateInput) {
        rateInput.disabled = true;
      }
      setStatus(statusEl, "Audio synthesis unavailable in this browser");
      return;
    }

    if (rateInput) {
      syncRateDisplay(rateInput, rateValueEl);
      const onRateChange = function () {
        syncRateDisplay(rateInput, rateValueEl);
      };
      rateInput.addEventListener("input", onRateChange);
      rateInput.addEventListener("change", onRateChange);
    }

    input.addEventListener("input", function () {
      if (activeRoot === root) {
        stopActive(true);
      }
    });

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

      const rawText = input.value;
      const lang = root.dataset.lectioFont || "latin";
      const prepared = phonemizer.prepareTtsInput(rawText, lang);
      if (prepared.empty) {
        setStatus(statusEl, "Enter text to listen");
        return;
      }

      const chunks =
        Array.isArray(prepared.chunks) && prepared.chunks.length > 0
          ? prepared.chunks.map(function (chunk) {
              return {
                ipa: chunk.ipa,
                words: Array.isArray(chunk.words)
                  ? chunk.words.map(function (word) {
                      return {
                        start: word.start,
                        end: word.end,
                        weight: word.weight,
                      };
                    })
                  : [],
              };
            })
          : typeof phonemizer.splitSentences === "function"
            ? phonemizer.splitSentences(prepared.ipa)
            : [prepared.ipa];
      if (chunks.length === 0) {
        setStatus(statusEl, "Enter text to listen");
        return;
      }

      stopActive(true);
      dispatchAudioStart();

      const requestToken = ++activeRequestId;
      activeRoot = root;
      activeButton = playBtn;
      activeStatus = statusEl;

      setButtonState(playBtn, "loading");
      setStatus(statusEl, "");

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
          getSelectedLengthScale(rateInput)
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

      try {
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
        clearActiveMarker();
        if (activeSource === source) {
          activeSource = null;
        }
        if (activeRoot === root) {
          activeRoot = null;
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

      const hasPreview = renderSpokenPreview(
        root,
        input,
        rawText,
        synthResult.timings
      );
      source.start(0);
      if (hasPreview) {
        startMarkerLoop(ctx);
      }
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

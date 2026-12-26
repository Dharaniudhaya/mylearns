/* ==========================================================================
   MyLearns Interactive Talking Guide Controller
   Drives pixel-aligned lip-sync frames, blinking, typewriter speech bubbles,
   mouse-follow 3D tilt parallax, and Web Speech API voice playback.
   ========================================================================== */

(function () {
  function initTalkingGuide(stageEl) {
    if (!stageEl) return null;

    const frameIdle = stageEl.querySelector('[data-frame="idle"]');
    const frameOpen = stageEl.querySelector('[data-frame="open"]');
    const frameOh = stageEl.querySelector('[data-frame="oh"]');
    const frameBlink = stageEl.querySelector('[data-frame="blink"]');
    const statusEl = stageEl.querySelector("[data-guide-status]");
    const captionEl = document.getElementById(stageEl.dataset.captionTarget || "guide-caption-text");
    const labelEl = document.getElementById(stageEl.dataset.labelTarget || "guide-caption-label");

    let speaking = false;
    let lipTimer = null;
    let blinkTimer = null;
    let typeTimer = null;
    let currentFrame = "idle";
    let lastFullText = "";

    function showFrame(name) {
      currentFrame = name;
      [
        ["idle", frameIdle],
        ["open", frameOpen],
        ["oh", frameOh],
        ["blink", frameBlink],
      ].forEach(([key, el]) => {
        if (el) el.classList.toggle("active", key === name);
      });
    }

    function scheduleBlink() {
      clearTimeout(blinkTimer);
      const delay = 2600 + Math.random() * 2800;
      blinkTimer = setTimeout(() => {
        if (!speaking && currentFrame === "idle") {
          showFrame("blink");
          setTimeout(() => {
            if (!speaking) showFrame("idle");
          }, 145);
        }
        scheduleBlink();
      }, delay);
    }

    function stopSpeaking() {
      speaking = false;
      clearInterval(lipTimer);
      clearInterval(typeTimer);
      if (captionEl && lastFullText) {
        captionEl.textContent = lastFullText;
      }
      stageEl.classList.remove("is-speaking");
      showFrame("idle");
      if (statusEl) statusEl.textContent = "Tap a phrase to talk";
    }

    function typeCaption(text, durationMs) {
      if (!captionEl) return;
      lastFullText = text;
      clearInterval(typeTimer);
      captionEl.textContent = "";
      let idx = 0;
      const stepMs = Math.max(18, Math.min(48, Math.floor(durationMs / Math.max(1, text.length))));
      typeTimer = setInterval(() => {
        idx += 1;
        captionEl.textContent = text.slice(0, idx);
        if (idx >= text.length) clearInterval(typeTimer);
      }, stepMs);
    }

    function runLipSyncCadence(estimatedMs) {
      clearInterval(lipTimer);
      const seq = ["open", "idle", "oh", "open", "idle", "open", "oh"];
      let step = 0;
      lipTimer = setInterval(() => {
        if (!speaking) {
          clearInterval(lipTimer);
          return;
        }
        showFrame(seq[step % seq.length]);
        step += 1;
      }, 135);

      // Guaranteed fallback stop even if browser has no TTS audio engine
      setTimeout(() => {
        if (speaking && (!("speechSynthesis" in window) || !window.speechSynthesis.speaking)) {
          stopSpeaking();
        }
      }, estimatedMs + 600);
    }

    function speakLine(text, langCode = "en-US", label = "Leo · MyLearns Host") {
      if (!text) return;
      stopSpeaking();
      speaking = true;
      stageEl.classList.add("is-speaking");
      if (statusEl) statusEl.textContent = "Speaking...";
      if (labelEl) labelEl.textContent = label;

      const estimatedMs = Math.max(1800, Math.min(9500, text.length * 68));
      typeCaption(text, estimatedMs * 0.78);
      runLipSyncCadence(estimatedMs);

      if ("speechSynthesis" in window) {
        try {
          window.speechSynthesis.cancel();
          const utter = new SpeechSynthesisUtterance(text);
          utter.lang = langCode;
          utter.rate = 0.96;
          utter.pitch = 1.03;

          const voices = window.speechSynthesis.getVoices();
          const match = voices.find((v) => v.lang.toLowerCase().startsWith(langCode.slice(0, 2).toLowerCase()));
          if (match) utter.voice = match;

          utter.onboundary = () => {
            if (!speaking) return;
            showFrame(Math.random() > 0.45 ? "open" : "oh");
          };
          utter.onend = () => stopSpeaking();
          utter.onerror = () => {
            // Keep visual talking cadence alive briefly if voice synthesis unavailable
            setTimeout(stopSpeaking, Math.min(2800, estimatedMs));
          };
          window.speechSynthesis.speak(utter);
        } catch (err) {
          setTimeout(stopSpeaking, estimatedMs);
        }
      } else {
        setTimeout(stopSpeaking, estimatedMs);
      }
    }

    // Subtle 3D mouse-follow perspective tilt
    if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches && window.innerWidth > 768) {
      window.addEventListener("pointermove", (e) => {
        const nx = (e.clientX / window.innerWidth) * 2 - 1;
        const ny = (e.clientY / window.innerHeight) * 2 - 1;
        const ry = nx * 7.5;
        const rx = -ny * 5.0;
        stageEl.style.transform = `perspective(1100px) rotateY(${ry}deg) rotateX(${rx}deg)`;
      });
    }

    // Clicking directly on the portrait makes him greet you!
    stageEl.addEventListener("click", () => {
      if (speaking) {
        if ("speechSynthesis" in window) window.speechSynthesis.cancel();
        stopSpeaking();
      } else {
        speakLine(
          stageEl.dataset.defaultLine || "Glad you stopped in! Ready to learn a new language together?",
          stageEl.dataset.defaultLang || "en-US",
          "Leo · Your Language Guide"
        );
      }
    });

    showFrame("idle");
    scheduleBlink();

    return { speakLine, stopSpeaking };
  }

  document.addEventListener("DOMContentLoaded", () => {
    const heroStage = document.getElementById("talking-guide-stage");
    const heroGuide = initTalkingGuide(heroStage);

    // Wire conversation prompt pills
    document.querySelectorAll("[data-guide-say]").forEach((btn) => {
      btn.addEventListener("click", () => {
        heroGuide?.speakLine(
          btn.dataset.guideSay,
          btn.dataset.guideLang || "en-US",
          btn.dataset.guideLabel || "Leo · Speaking"
        );
      });
    });

    // Wire custom "Ask Leo to say anything" form
    const talkForm = document.getElementById("guide-talk-form");
    if (talkForm) {
      talkForm.addEventListener("submit", (e) => {
        e.preventDefault();
        const input = document.getElementById("guide-talk-input");
        const val = input?.value.trim();
        if (!val) return;
        heroGuide?.speakLine(val, "en-US", "Leo · Custom Speech");
        input.value = "";
      });
    }

    // Hero stage toggle: Talk Guide vs 3D Walk/Run Explorer
    document.querySelectorAll("[data-hero-view-btn]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const target = btn.dataset.heroViewBtn;
        document.querySelectorAll("[data-hero-view-btn]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        const talkView = document.getElementById("hero-view-talk");
        const walkView = document.getElementById("hero-view-3d");
        if (talkView && walkView) {
          talkView.hidden = target !== "talk";
          walkView.hidden = target !== "3d";
          if (target === "3d") {
            window.dispatchEvent(new Event("resize"));
          }
        }
      });
    });

    // Auto-greet gently on first click/interaction (browsers require gesture for audio)
    const dashStage = document.getElementById("dashboard-guide-stage");
    const dashGuide = initTalkingGuide(dashStage);
    document.getElementById("dashboard-guide-greet")?.addEventListener("click", () => {
      const btn = document.getElementById("dashboard-guide-greet");
      dashGuide?.speakLine(
        btn.dataset.line || "Welcome back! Let's keep your streak alive today.",
        btn.dataset.lang || "en-US",
        "Leo · Speaking"
      );
    });
  });
})();

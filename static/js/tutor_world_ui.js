/* ==========================================================================
   MyLearns Interactive 3D Tutor World Controller
   Coordinates the rigged Xbot.glb AnimationMixer, the preserved Leo talking
   PIP portrait (lip-sync + blinking), Web Speech API STT/TTS, Django tutor
   APIs (/api/tutor/chat/, /check/, /zone/), and live XP celebrations.
   ========================================================================== */

document.addEventListener("DOMContentLoaded", () => {
  const root = document.getElementById("tutor-world-app");
  if (!root) return;

  let activeLang = root.dataset.langCode || "ja";
  let activeSpeechCode = root.dataset.speechCode || "ja-JP";
  let activeZone = "conversation";
  let currentExercise = null;
  let sprintMode = false;

  const chatLog = document.getElementById("tutor-chat-log");
  const quickReplies = document.getElementById("tutor-quick-replies");
  const exerciseBox = document.getElementById("tutor-exercise-box");
  const statusChip = document.getElementById("world-status-chip");
  const transcriptBar = document.getElementById("tutor-transcript-bar");
  const micBtn = document.getElementById("tutor-mic-btn");
  const msgInput = document.getElementById("tutor-msg-input");
  const langSelect = document.getElementById("world-lang-select");

  // ---------- Preserved Leo Talking PIP Lip-Sync ----------
  const pip = document.getElementById("world-leo-pip");
  let pipSpeaking = false;
  let pipTimer = null;
  let pipBlinkTimer = null;

  function setPipFrame(name) {
    if (!pip) return;
    pip.querySelectorAll("img[data-pip-frame]").forEach((img) => {
      img.classList.toggle("active", img.dataset.pipFrame === name);
    });
  }

  function schedulePipBlink() {
    clearTimeout(pipBlinkTimer);
    pipBlinkTimer = setTimeout(() => {
      if (!pipSpeaking) {
        setPipFrame("blink");
        setTimeout(() => !pipSpeaking && setPipFrame("idle"), 140);
      }
      schedulePipBlink();
    }, 3000 + Math.random() * 2600);
  }
  schedulePipBlink();

  function stopTutorSpeechVisual() {
    pipSpeaking = false;
    clearInterval(pipTimer);
    pip?.classList.remove("is-speaking");
    setPipFrame("idle");
  }

  function tutorSpeak(text, speechCode = "en-US", emotion = "talk") {
    if (!text) return;
    stopTutorSpeechVisual();
    pipSpeaking = true;
    pip?.classList.add("is-speaking");
    world?.setState(emotion);

    const seq = ["open", "idle", "oh", "open", "idle"];
    let idx = 0;
    pipTimer = setInterval(() => {
      if (!pipSpeaking) return clearInterval(pipTimer);
      setPipFrame(seq[idx % seq.length]);
      idx += 1;
    }, 135);

    const fallbackMs = Math.max(1800, Math.min(8500, text.length * 60));
    const endSpeech = () => {
      stopTutorSpeechVisual();
      if (["talk", "wave", "ask"].includes(world?.state)) world?.setState("idle");
    };

    if ("speechSynthesis" in window) {
      try {
        window.speechSynthesis.cancel();
        const u = new SpeechSynthesisUtterance(text);
        u.lang = speechCode;
        u.rate = 0.96;
        const voices = window.speechSynthesis.getVoices();
        const match = voices.find((v) => v.lang.toLowerCase().startsWith(speechCode.slice(0, 2).toLowerCase()));
        if (match) u.voice = match;
        u.onend = endSpeech;
        u.onerror = () => setTimeout(endSpeech, 1800);
        window.speechSynthesis.speak(u);
      } catch (e) {
        setTimeout(endSpeech, fallbackMs);
      }
    } else {
      setTimeout(endSpeech, fallbackMs);
    }
    setTimeout(() => {
      if (pipSpeaking && (!("speechSynthesis" in window) || !window.speechSynthesis.speaking)) endSpeech();
    }, fallbackMs + 700);
  }

  // ---------- Mount Rigged 3D World ----------
  const world = window.MyLearnsRiggedTutor
    ? new MyLearnsRiggedTutor.RiggedTutorController("world-3d-canvas", {
        modelUrl: "/static/models/Xbot.glb",
        worldMode: true,
        initialState: "wave",
        onLoad: (info) => {
          if (statusChip) {
            statusChip.textContent = info.rigged
              ? `Rigged 3D Tutor Ready · ${info.clips.length} clips`
              : "3D Tutor Ready";
          }
        },
        onStateChange: (mode) => {
          document.querySelectorAll("[data-world-anim]").forEach((b) => {
            b.classList.toggle("active", b.dataset.worldAnim === mode);
          });
        },
        onZoneArrive: (zone) => {
          loadZone(zone.id);
        },
      })
    : null;

  // ---------- Chat & UI Helpers ----------
  function addMessage(text, who = "tutor", extras = {}) {
    const div = document.createElement("div");
    div.className = `chat-msg ${who}`;
    const safeHtml = text
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
      .replace(/\*(.+?)\*/g, "<em>$1</em>");
    div.innerHTML = `<div>${safeHtml}</div>`;

    if (who === "tutor" && (extras.speech_text || extras.target_speech)) {
      const meta = document.createElement("div");
      meta.className = "chat-msg-meta";
      if (extras.speech_text) {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "stage-btn";
        btn.textContent = "🔊 Listen";
        btn.addEventListener("click", () => tutorSpeak(extras.speech_text, extras.speech_code || "en-US", "talk"));
        meta.appendChild(btn);
      }
      if (extras.target_speech && extras.target_speech !== extras.speech_text) {
        const btn2 = document.createElement("button");
        btn2.type = "button";
        btn2.className = "stage-btn";
        btn2.textContent = "🎧 Hear Phrase";
        btn2.addEventListener("click", () => tutorSpeak(extras.target_speech, extras.target_speech_code || activeSpeechCode, "talk"));
        meta.appendChild(btn2);
      }
      div.appendChild(meta);
    }

    chatLog.appendChild(div);
    chatLog.scrollTop = chatLog.scrollHeight;
  }

  function renderQuickReplies(list = []) {
    quickReplies.innerHTML = "";
    list.forEach((qr) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "stage-btn";
      btn.textContent = qr.label;
      btn.addEventListener("click", () => sendChat(qr.message));
      quickReplies.appendChild(btn);
    });
  }

  function renderExercise(ex) {
    currentExercise = ex;
    if (!ex) {
      exerciseBox.hidden = true;
      return;
    }
    exerciseBox.hidden = false;
    const isChoice = ex.options && ex.options.length > 0;
    let html = `
      <div style="display:flex; justify-content:space-between; align-items:center;">
        <span class="tag tag-wine">${ex.module_slug}</span>
        <span class="tag tag-gold">+${ex.xp_reward} XP</span>
      </div>
      <h4>${ex.prompt || ex.title}</h4>
      <div style="font-size:1.15rem; font-weight:600; color:#fff;">${ex.module_slug === "listening" ? "Tap Play Audio to listen" : ex.target_text}</div>
      ${ex.phonetic ? `<div class="text-gold" style="font-size:0.82rem;">${ex.phonetic}</div>` : ""}
      <div style="display:flex; flex-wrap:wrap; gap:6px; margin-top:10px;">
        <button type="button" class="stage-btn" id="ex-play-btn">🔊 Play Audio</button>
        <button type="button" class="stage-btn" id="ex-slow-btn">🐢 Slow</button>
        ${!isChoice ? `<button type="button" class="stage-btn" id="ex-mic-btn">🎙 Repeat & Score</button>` : ""}
      </div>
    `;
    if (isChoice) {
      html += `<div class="tutor-ex-options">${ex.options.map((o) => `<button type="button" class="quiz-option" data-ex-choice="${o.replace(/"/g, "&quot;")}">${o}</button>`).join("")}</div>`;
    }
    exerciseBox.innerHTML = html;

    document.getElementById("ex-play-btn")?.addEventListener("click", () => tutorSpeak(ex.target_text, ex.speech_code || activeSpeechCode, "talk"));
    document.getElementById("ex-slow-btn")?.addEventListener("click", () => {
      MyLearns.speak(ex.target_text, ex.speech_code || activeSpeechCode, 0.68);
      world?.setState("listen");
    });
    document.getElementById("ex-mic-btn")?.addEventListener("click", () => startVoiceCapture(ex));

    exerciseBox.querySelectorAll("[data-ex-choice]").forEach((opt) => {
      opt.addEventListener("click", () => checkAnswer(ex, opt.dataset.exChoice, "choice"));
    });
  }

  // ---------- Backend Calls ----------
  async function loadZone(zoneId) {
    activeZone = zoneId;
    document.querySelectorAll("[data-world-zone]").forEach((b) => b.classList.toggle("active", b.dataset.worldZone === zoneId));
    const res = await fetch(`/learn/api/tutor/zone/${encodeURIComponent(activeLang)}/${encodeURIComponent(zoneId)}/`);
    const data = await res.json();
    if (!data.ok) return;
    activeSpeechCode = data.speech_code || activeSpeechCode;
    addMessage(data.intro, "tutor", { speech_text: data.intro, speech_code: "en-US" });
    world?.setState(data.emotion || "wave");
    tutorSpeak(data.intro, "en-US", data.emotion || "talk");
    renderExercise(data.exercises && data.exercises[0] ? data.exercises[0] : null);
  }

  async function sendChat(message) {
    if (!message.trim()) return;
    addMessage(message, "user");
    world?.setState("think");
    const res = await MyLearns.postJSON("/learn/api/tutor/chat/", {
      message,
      lang_code: activeLang,
      zone: activeZone,
    });
    if (!res.ok) return;
    addMessage(res.reply, "tutor", res);
    renderQuickReplies(res.quick_replies || []);
    if (res.exercise) renderExercise(res.exercise);
    tutorSpeak(res.speech_text || res.reply, res.speech_code || "en-US", res.emotion || "talk");
  }

  async function checkAnswer(ex, userAnswer, source = "text") {
    const res = await MyLearns.postJSON("/learn/api/tutor/check/", {
      item_id: ex ? ex.id : null,
      expected: ex ? (ex.correct_answer || ex.target_text) : "",
      user_answer: userAnswer,
      source,
      lang_code: activeLang,
    });
    if (!res.ok) return;

    const fullMsg = res.mistake_tip ? `${res.feedback} ${res.mistake_tip}` : res.feedback;
    addMessage(fullMsg, "tutor", { speech_text: fullMsg, speech_code: "en-US" });
    world?.setState(res.emotion || (res.correct ? "celebrate" : "think"));
    tutorSpeak(res.feedback, "en-US", res.emotion || "talk");

    if (res.correct) {
      MyLearns.launchConfetti(32);
      if (res.reward) MyLearns.showRewardModal(res.reward);
    }
  }

  // ---------- Honest Web Speech API Microphone Capture ----------
  function startVoiceCapture(targetEx = null) {
    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!Recognition) {
      transcriptBar.textContent = "Speech recognition isn't available in this browser (use Chrome/Edge or type below).";
      MyLearns.toast("Microphone recognition requires Chrome or Edge.");
      return;
    }
    const rec = new Recognition();
    rec.lang = targetEx ? (targetEx.speech_code || activeSpeechCode) : "en-US";
    rec.interimResults = true;
    rec.maxAlternatives = 1;

    micBtn?.classList.add("listening");
    world?.setState("listen");
    transcriptBar.textContent = "Listening... speak now!";

    let finalText = "";
    rec.onresult = (event) => {
      let interim = "";
      for (let i = event.resultIndex; i < event.results.length; i++) {
        const chunk = event.results[i][0].transcript;
        if (event.results[i].isFinal) finalText += chunk;
        else interim += chunk;
      }
      transcriptBar.textContent = `Heard: "${(finalText || interim).trim()}"`;
    };

    rec.onend = () => {
      micBtn?.classList.remove("listening");
      const captured = finalText.trim();
      if (!captured) {
        transcriptBar.textContent = "No speech detected — try speaking closer to the mic or typing below.";
        world?.setState("ask");
        return;
      }
      addMessage(`🎙 "${captured}"`, "user");
      if (targetEx) {
        checkAnswer(targetEx, captured, "voice");
      } else {
        sendChat(captured);
      }
    };

    rec.onerror = () => {
      micBtn?.classList.remove("listening");
      transcriptBar.textContent = "Microphone access denied or unavailable. Type your message instead.";
      world?.setState("idle");
    };

    rec.start();
  }

  // ---------- Bind Controls ----------
  document.getElementById("tutor-chat-form")?.addEventListener("submit", (e) => {
    e.preventDefault();
    const val = msgInput.value.trim();
    if (!val) return;
    msgInput.value = "";
    sendChat(val);
  });

  micBtn?.addEventListener("click", () => startVoiceCapture(null));

  document.querySelectorAll("[data-world-zone]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const zid = btn.dataset.worldZone;
      if (world) {
        world.goToZone(zid, sprintMode);
      } else {
        loadZone(zid);
      }
    });
  });

  document.getElementById("world-sprint-toggle")?.addEventListener("click", (e) => {
    sprintMode = !sprintMode;
    e.currentTarget.classList.toggle("active", sprintMode);
    e.currentTarget.textContent = sprintMode ? "🏃 Sprint: ON" : "🚶 Walk Mode";
  });

  document.querySelectorAll("[data-world-anim]").forEach((btn) => {
    btn.addEventListener("click", () => {
      world?.setState(btn.dataset.worldAnim);
      if (btn.dataset.worldAnim === "celebrate") MyLearns.launchConfetti(26);
    });
  });

  langSelect?.addEventListener("change", () => {
    activeLang = langSelect.value;
    activeSpeechCode = langSelect.options[langSelect.selectedIndex].dataset.speech || "en-US";
    addMessage(`Switched tutor language to **${langSelect.options[langSelect.selectedIndex].text}**!`, "tutor");
    loadZone(activeZone);
  });

  pip?.addEventListener("click", () => {
    tutorSpeak("Hello! Click any learning zone to watch me walk over, or ask me a grammar or speaking question!", "en-US", "wave");
  });

  // Initial welcome greeting
  renderQuickReplies([
    { label: "Greet me", message: "Hello! How are you?" },
    { label: "Teach a word", message: "Teach me a new vocabulary word" },
    { label: "Grammar tip", message: "Explain a grammar rule" },
    { label: "Quiz me!", message: "Give me a quick challenge" },
  ]);
  addMessage("Welcome to the **MyLearns 3D Tutor World**! Click any destination ring on the floor (or below) to watch me walk/run there, ask me a question, or tap the **microphone** to speak.", "tutor", {
    speech_text: "Welcome to the MyLearns 3D Tutor World! Click any destination to watch me walk there, or ask me anything.",
    speech_code: "en-US",
  });
});

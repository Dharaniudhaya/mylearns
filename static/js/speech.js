/* ==========================================================================
   MyLearns Voice & Pronunciation Engine (Web Speech API)
   ========================================================================== */

(function () {
  window.MyLearns = window.MyLearns || {};

  MyLearns.speak = function (text, langCode = "en-US", rate = 0.94) {
    if (!("speechSynthesis" in window)) {
      MyLearns.toast("Voice playback isn't supported in this browser.");
      return;
    }
    try {
      window.speechSynthesis.cancel();
      const utter = new SpeechSynthesisUtterance(text);
      utter.lang = langCode;
      utter.rate = rate;
      utter.pitch = 1.0;

      const voices = window.speechSynthesis.getVoices();
      const matched = voices.find((v) => v.lang.toLowerCase().startsWith(langCode.slice(0, 2).toLowerCase()));
      if (matched) utter.voice = matched;

      window.speechSynthesis.speak(utter);
    } catch (err) {
      MyLearns.toast("Unable to play audio right now.");
    }
  };

  MyLearns.listenAndScore = function (targetText, langCode, onResult) {
    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!Recognition) {
      MyLearns.toast("Speech recognition requires Chrome/Edge. Try the audio playback button!");
      return null;
    }
    const rec = new Recognition();
    rec.lang = langCode || "en-US";
    rec.interimResults = false;
    rec.maxAlternatives = 1;

    rec.onresult = (event) => {
      const spoken = (event.results[0][0].transcript || "").trim();
      const confidence = Math.round((event.results[0][0].confidence || 0.8) * 100);
      const norm = (s) => s.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, "");
      const matched = norm(spoken) && norm(targetText).includes(norm(spoken).slice(0, 4));
      onResult({ spoken, confidence: matched ? Math.max(85, confidence) : confidence, matched });
    };

    rec.onerror = () => {
      onResult({ error: "Could not hear audio clearly. Please allow microphone access and try again." });
    };

    rec.start();
    return rec;
  };
})();

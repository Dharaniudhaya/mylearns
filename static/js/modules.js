/* ==========================================================================
   MyLearns Interactive Module Logic
   Handles completing lessons, XP celebrations, bookmarks, quizzes,
   flashcards, speaking practice, writing checks, and live translation lookup.
   ========================================================================== */

document.addEventListener("DOMContentLoaded", () => {
  // 1. Mount dashboard 3D companion if present
  const dashCanvas = document.getElementById("dashboard-3d-canvas");
  let dashStage = null;
  if (dashCanvas && window.MyLearnsStage) {
    dashStage = MyLearnsStage.mountStage("dashboard-3d-canvas", {
      initialState: dashCanvas.dataset.mood || "walk",
      avatarStyle: dashCanvas.dataset.avatar || "wine_blazer",
      cameraY: 1.45,
      cameraZ: 3.7,
      lookAtY: 1.02,
      showGlyphs: false,
      compact: true,
    });
    document.querySelectorAll("[data-companion-mode]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-companion-mode]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        dashStage?.setState(btn.dataset.companionMode);
      });
    });
  }

  // 2. Complete Lesson buttons
  document.querySelectorAll("[data-complete-url]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      btn.disabled = true;
      const orig = btn.textContent;
      btn.textContent = "Saving...";
      try {
        const res = await MyLearns.postJSON(btn.dataset.completeUrl, { score: 100 });
        if (res.ok) {
          btn.textContent = "Completed ✓";
          btn.classList.remove("btn-primary");
          btn.classList.add("btn-ghost");
          btn.disabled = false;
          MyLearns.showRewardModal(res);
          dashStage?.setState(res.character_reaction || "celebrate");
        } else {
          btn.textContent = orig;
          btn.disabled = false;
          MyLearns.toast(res.error || "Could not save progress.");
        }
      } catch (err) {
        btn.textContent = orig;
        btn.disabled = false;
        MyLearns.toast("Network error while saving progress.");
      }
    });
  });

  // 3. Bookmark toggle buttons
  document.querySelectorAll("[data-bookmark-btn]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const payload = {
        lang_code: btn.dataset.lang,
        term: btn.dataset.term,
        phonetic: btn.dataset.phonetic || "",
        translation: btn.dataset.translation || "",
      };
      const res = await MyLearns.postJSON(btn.dataset.url, payload);
      if (res.ok) {
        btn.textContent = res.bookmarked ? "Saved ★" : "Bookmark ☆";
        btn.classList.toggle("active", res.bookmarked);
        MyLearns.toast(res.message);
        if (res.new_badges && res.new_badges.length) {
          MyLearns.launchConfetti(26);
          MyLearns.toast(`Badge unlocked: ${res.new_badges[0].title}!`);
        }
      }
    });
  });

  // 4. Audio pronunciation buttons
  document.querySelectorAll("[data-speak]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const rate = parseFloat(btn.dataset.rate || "0.94");
      MyLearns.speak(btn.dataset.speak, btn.dataset.lang || "en-US", rate);
    });
  });

  // 5. Speaking microphone check
  document.querySelectorAll("[data-mic-target]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const out = document.getElementById(btn.dataset.outputId);
      if (out) out.textContent = "Listening... speak the phrase aloud now.";
      MyLearns.listenAndScore(btn.dataset.micTarget, btn.dataset.lang, (result) => {
        if (!out) return;
        if (result.error) {
          out.textContent = result.error;
        } else {
          out.textContent = result.matched
            ? `Great pronunciation! Heard: "${result.spoken}" (${result.confidence}% confidence)`
            : `Heard: "${result.spoken}" — try listening once more and repeating slowly.`;
          if (result.matched) MyLearns.launchConfetti(18);
        }
      });
    });
  });

  // 6. 3D Flashcard flip
  document.querySelectorAll(".flashcard-wrap").forEach((card) => {
    card.addEventListener("click", (e) => {
      if (e.target.closest("button")) return;
      card.classList.toggle("flipped");
    });
  });

  // 7. Quiz & Multiple-Choice options (Quizzes, Listening, Daily Challenge)
  document.querySelectorAll("[data-quiz-group]").forEach((group) => {
    const answer = (group.dataset.answer || "").trim();
    const completeUrl = group.dataset.completeUrl;
    const feedback = group.querySelector(".quiz-feedback");
    let locked = false;

    group.querySelectorAll(".quiz-option").forEach((opt) => {
      opt.addEventListener("click", async () => {
        if (locked) return;
        const chosen = opt.dataset.value.trim();
        if (chosen === answer) {
          locked = true;
          opt.classList.add("correct");
          if (feedback) feedback.textContent = "Correct! Awarding your XP reward...";
          if (completeUrl) {
            const res = await MyLearns.postJSON(completeUrl, { score: 100 });
            if (res.ok) MyLearns.showRewardModal(res);
          }
        } else {
          opt.classList.add("wrong");
          if (feedback) feedback.textContent = "Not quite — listen carefully or try another option!";
        }
      });
    });
  });

  // 8. Writing prompt reveal / self-check
  document.querySelectorAll("[data-reveal-target]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = document.getElementById(btn.dataset.revealTarget);
      if (target) target.hidden = !target.hidden;
    });
  });

  // 9. Live Translation lookup tool
  const transForm = document.getElementById("translation-tool-form");
  if (transForm) {
    transForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const q = document.getElementById("trans-query")?.value.trim() || "";
      const lang = document.getElementById("trans-lang")?.value || "";
      const resultsBox = document.getElementById("trans-results");
      if (!q || !resultsBox) return;
      resultsBox.innerHTML = `<p class="text-muted">Searching phrasebook...</p>`;
      const res = await fetch(`${transForm.dataset.url}?q=${encodeURIComponent(q)}&lang=${encodeURIComponent(lang)}`);
      const data = await res.json();
      if (!data.results || !data.results.length) {
        resultsBox.innerHTML = `<p class="text-muted">No exact match found yet — try words like "hello", "thank you", "dream", or "friend".</p>`;
        return;
      }
      resultsBox.innerHTML = data.results
        .map(
          (r) => `
          <div class="history-row" style="align-items:center;">
            <div>
              <strong>${r.flag} ${r.term}</strong>
              <div class="text-muted" style="font-size:0.82rem;">${r.phonetic ? r.phonetic + " · " : ""}${r.translation}</div>
            </div>
            <button type="button" class="btn btn-ghost btn-sm" onclick="MyLearns.speak('${r.term.replace(/'/g, "\\'")}', '${r.speech_code}')">Listen</button>
          </div>`
        )
        .join("");
    });
  }

  // 10. Claim Daily Mission buttons
  document.querySelectorAll("[data-claim-url]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const res = await MyLearns.postJSON(btn.dataset.claimUrl, {});
      if (res.ok) {
        btn.textContent = "Claimed ✓";
        btn.disabled = true;
        MyLearns.showRewardModal({ xp_awarded: res.xp_awarded, xp_total: res.xp_total, level: res.level });
      } else {
        MyLearns.toast(res.error || "Unable to claim mission.");
      }
    });
  });
});

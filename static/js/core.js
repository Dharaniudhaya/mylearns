/* ==========================================================================
   MyLearns Core Utilities — CSRF Fetch, Toasts, 3D Tilt Cards, Confetti
   ========================================================================== */

(function () {
  window.MyLearns = window.MyLearns || {};

  function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== "") {
      const cookies = document.cookie.split(";");
      for (let i = 0; i < cookies.length; i++) {
        const cookie = cookies[i].trim();
        if (cookie.startsWith(name + "=")) {
          cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
          break;
        }
      }
    }
    return cookieValue;
  }

  MyLearns.csrfToken = function () {
    return getCookie("csrftoken") || document.querySelector('meta[name="csrf-token"]')?.content || "";
  };

  MyLearns.postJSON = async function (url, data = {}) {
    const res = await fetch(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": MyLearns.csrfToken(),
        "X-Requested-With": "XMLHttpRequest",
      },
      body: JSON.stringify(data),
    });
    return res.json();
  };

  MyLearns.toast = function (message, duration = 3400) {
    let stack = document.querySelector(".toast-stack");
    if (!stack) {
      stack = document.createElement("div");
      stack.className = "toast-stack";
      document.body.appendChild(stack);
    }
    const el = document.createElement("div");
    el.className = "toast";
    el.textContent = message;
    stack.appendChild(el);
    setTimeout(() => {
      el.style.opacity = "0";
      el.style.transform = "translateX(20px)";
      el.style.transition = "all 0.3s ease";
      setTimeout(() => el.remove(), 320);
    }, duration);
  };

  MyLearns.launchConfetti = function (count = 36) {
    const colors = ["#ffffff", "#e2c9a6", "#8c1545", "#4b001f", "#d7c3ca"];
    for (let i = 0; i < count; i++) {
      const piece = document.createElement("div");
      piece.className = "confetti-piece";
      piece.style.left = `${Math.random() * 100}vw`;
      piece.style.background = colors[i % colors.length];
      piece.style.setProperty("--dx", `${(Math.random() - 0.5) * 260}px`);
      piece.style.animationDelay = `${Math.random() * 0.45}s`;
      piece.style.width = `${6 + Math.random() * 6}px`;
      piece.style.height = `${10 + Math.random() * 9}px`;
      document.body.appendChild(piece);
      setTimeout(() => piece.remove(), 2700);
    }
  };

  MyLearns.showRewardModal = function (payload) {
    const backdrop = document.getElementById("xp-modal-backdrop");
    if (!backdrop) return;
    const titleEl = document.getElementById("xp-modal-title");
    const amtEl = document.getElementById("xp-modal-amount");
    const subEl = document.getElementById("xp-modal-sub");
    if (titleEl) {
      titleEl.textContent = payload.leveled_up ? `Level Up! Level ${payload.level}` : "Lesson Mastered";
    }
    if (amtEl) amtEl.textContent = `+${payload.xp_awarded || 25} XP`;
    let extra = `${payload.xp_total || 0} total XP · ${payload.streak || 1}-day streak`;
    if (payload.new_badges && payload.new_badges.length) {
      extra += ` · Badge unlocked: ${payload.new_badges[0].title}`;
    } else if (payload.missions_done && payload.missions_done.length) {
      extra += ` · Mission complete: ${payload.missions_done[0]}`;
    }
    if (subEl) subEl.textContent = extra;
    backdrop.classList.add("open");
    MyLearns.launchConfetti(payload.leveled_up ? 60 : 32);

    // Update live navbar XP chips
    const navXp = document.getElementById("nav-xp-val");
    const navStreak = document.getElementById("nav-streak-val");
    if (navXp && payload.xp_total !== undefined) navXp.textContent = `${payload.xp_total} XP`;
    if (navStreak && payload.streak !== undefined) navStreak.textContent = `${payload.streak}d`;
  };

  // Navbar scroll glass state & mobile toggle
  document.addEventListener("DOMContentLoaded", () => {
    const nav = document.querySelector(".site-nav");
    const toggle = document.querySelector(".nav-toggle");
    if (nav) {
      const onScroll = () => nav.classList.toggle("scrolled", window.scrollY > 18);
      window.addEventListener("scroll", onScroll, { passive: true });
      onScroll();
    }
    if (toggle && nav) {
      toggle.addEventListener("click", () => nav.classList.toggle("mobile-open"));
    }

    // Close XP modal
    const modal = document.getElementById("xp-modal-backdrop");
    document.getElementById("xp-modal-close")?.addEventListener("click", () => modal?.classList.remove("open"));
    modal?.addEventListener("click", (e) => {
      if (e.target === modal) modal.classList.remove("open");
    });

    // Auto-dismiss Django flash messages after 4.2s
    document.querySelectorAll(".toast[data-autodismiss]").forEach((t, i) => {
      setTimeout(() => {
        t.style.opacity = "0";
        t.style.transform = "translateX(20px)";
        t.style.transition = "all 0.3s ease";
        setTimeout(() => t.remove(), 320);
      }, 3600 + i * 450);
    });

    // Animate progress bars on viewport entry
    document.querySelectorAll(".progress-fill[data-progress]").forEach((bar) => {
      const val = parseFloat(bar.dataset.progress || "0");
      requestAnimationFrame(() => {
        setTimeout(() => (bar.style.width = `${Math.min(100, Math.max(0, val))}%`), 160);
      });
    });

    // Interactive 3D tilt cards (disabled on touch/reduced motion)
    if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches && window.innerWidth > 768) {
      document.querySelectorAll(".tilt-card").forEach((card) => {
        card.addEventListener("mousemove", (e) => {
          const rect = card.getBoundingClientRect();
          const x = e.clientX - rect.left;
          const y = e.clientY - rect.top;
          const rx = ((y / rect.height) - 0.5) * -7;
          const ry = ((x / rect.width) - 0.5) * 7;
          card.style.setProperty("--mx", `${(x / rect.width) * 100}%`);
          card.style.setProperty("--my", `${(y / rect.height) * 100}%`);
          card.style.transform = `perspective(900px) rotateX(${rx}deg) rotateY(${ry}deg) translateY(-4px)`;
        });
        card.addEventListener("mouseleave", () => {
          card.style.transform = "";
        });
      });
    }
  });
})();

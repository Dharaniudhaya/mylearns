/* ==========================================================================
   MyLearns GSAP Motion Layer — ScrollTrigger Reveals, Counters & Parallax
   ========================================================================== */

document.addEventListener("DOMContentLoaded", () => {
  const prefersReduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const reveals = document.querySelectorAll(".reveal-up");

  if (prefersReduced) {
    reveals.forEach((el) => el.classList.add("is-visible"));
    return;
  }

  if (window.gsap) {
    if (window.ScrollTrigger) {
      gsap.registerPlugin(ScrollTrigger);
    }

    // Smooth hero entrance
    const heroEls = document.querySelectorAll(".hero-animate");
    if (heroEls.length) {
      gsap.from(heroEls, {
        y: 26,
        opacity: 0,
        duration: 0.85,
        stagger: 0.1,
        ease: "power3.out",
        clearProps: "transform",
      });
    }

    // Scroll reveals
    reveals.forEach((el) => {
      gsap.to(el, {
        opacity: 1,
        y: 0,
        duration: 0.72,
        ease: "power3.out",
        scrollTrigger: window.ScrollTrigger
          ? { trigger: el, start: "top 88%", once: true }
          : undefined,
      });
    });

    // Subtle parallax for glowing atmospheric orbs
    document.querySelectorAll(".hero-glow-orb").forEach((orb, idx) => {
      if (window.ScrollTrigger) {
        gsap.to(orb, {
          y: idx % 2 === 0 ? 90 : -70,
          ease: "none",
          scrollTrigger: {
            trigger: ".hero-section",
            start: "top top",
            end: "bottom top",
            scrub: true,
          },
        });
      }
    });
  } else {
    // Graceful IntersectionObserver fallback if GSAP CDN is unavailable
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            io.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12 }
    );
    reveals.forEach((el) => io.observe(el));
  }

  // Animated number counters
  document.querySelectorAll("[data-counter]").forEach((el) => {
    const target = parseInt(el.dataset.counter, 10) || 0;
    const suffix = el.dataset.suffix || "";
    const duration = 1100;
    const start = performance.now();
    const tick = (now) => {
      const p = Math.min(1, (now - start) / duration);
      const eased = 1 - Math.pow(1 - p, 3);
      el.textContent = `${Math.round(target * eased)}${suffix}`;
      if (p < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  });
});

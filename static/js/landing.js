/* ==========================================================================
   MyLearns Landing Page Controller
   Connects hero rigged 3D tutor (Xbot.glb + AnimationMixer) and secondary
   gamification companion preview.
   ========================================================================== */

document.addEventListener("DOMContentLoaded", () => {
  let heroRig = null;

  if (window.MyLearnsRiggedTutor) {
    heroRig = new MyLearnsRiggedTutor.RiggedTutorController("hero-3d-canvas", {
      modelUrl: "/static/models/Xbot.glb",
      worldMode: false,
      initialState: "idle",
      onStateChange: (mode) => {
        document.querySelectorAll(".stage-btn[data-state]").forEach((b) => {
          b.classList.toggle("active", b.dataset.state === mode);
        });
      },
    });
  } else if (window.MyLearnsStage) {
    heroRig = MyLearnsStage.mountStage("hero-3d-canvas", {
      initialState: "walk",
      avatarStyle: "wine_blazer",
      cameraY: 1.46,
      cameraZ: 4.05,
      lookAtY: 1.05,
      showGlyphs: true,
    });
  }

  document.querySelectorAll(".stage-btn[data-state]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".stage-btn[data-state]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      const mode = btn.dataset.state;
      heroRig?.setState(mode);
      if (mode === "celebrate") {
        MyLearns.launchConfetti(28);
      }
    });
  });

  // Mount secondary companion character in gamification showcase
  if (window.MyLearnsStage) {
    const previewStage = MyLearnsStage.mountStage("companion-preview-canvas", {
      initialState: "run",
      avatarStyle: "ivory_envoy",
      cameraY: 1.45,
      cameraZ: 3.9,
      lookAtY: 1.05,
      showGlyphs: false,
      compact: true,
    });

    document.querySelectorAll("[data-preview-state]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-preview-state]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        previewStage?.setState(btn.dataset.previewState);
      });
    });
  }
});

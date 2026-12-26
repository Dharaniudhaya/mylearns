/* ==========================================================================
   MyLearns Three.js Stage Builder
   Builds the immersive wine-red & obsidian 3D hero scene, floating glyphs,
   reflective pedestal, drag-to-orbit camera, and dashboard mini-companion.
   ========================================================================== */

(function () {
  function createGlyphSprite(char, size = 128) {
    const canvas = document.createElement("canvas");
    canvas.width = size;
    canvas.height = size;
    const ctx = canvas.getContext("2d");

    // Subtle glass disc background
    ctx.beginPath();
    ctx.arc(size / 2, size / 2, size * 0.42, 0, Math.PI * 2);
    const grad = ctx.createRadialGradient(size * 0.38, size * 0.32, 6, size / 2, size / 2, size * 0.44);
    grad.addColorStop(0, "rgba(130, 20, 62, 0.72)");
    grad.addColorStop(1, "rgba(25, 5, 13, 0.45)");
    ctx.fillStyle = grad;
    ctx.fill();
    ctx.lineWidth = 2;
    ctx.strokeStyle = "rgba(255, 255, 255, 0.25)";
    ctx.stroke();

    ctx.fillStyle = "#ffffff";
    ctx.font = `600 ${Math.round(size * 0.42)}px Outfit, Inter, sans-serif`;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(char, size / 2, size / 2 + 2);

    const tex = new THREE.CanvasTexture(canvas);
    const mat = new THREE.SpriteMaterial({ map: tex, transparent: true, opacity: 0.9 });
    return new THREE.Sprite(mat);
  }

  function mountStage(canvasId, options = {}) {
    const canvas = document.getElementById(canvasId);
    if (!canvas || !window.THREE || !window.MyLearnsCharacter) return null;

    const scene = new THREE.Scene();
    const width = canvas.clientWidth || 500;
    const height = canvas.clientHeight || 480;

    const camera = new THREE.PerspectiveCamera(38, width / height, 0.1, 100);
    camera.position.set(0, options.cameraY || 1.48, options.cameraZ || 4.15);

    const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: "high-performance" });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(width, height, false);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    if (THREE.SRGBColorSpace) renderer.outputColorSpace = THREE.SRGBColorSpace;

    // Luxury wine-red & warm ivory three-point studio lighting
    const hemi = new THREE.HemisphereLight(0xf6eaee, 0x2b0314, 0.85);
    scene.add(hemi);

    const keyLight = new THREE.DirectionalLight(0xfff5f0, 1.85);
    keyLight.position.set(3.2, 4.8, 3.6);
    keyLight.castShadow = true;
    keyLight.shadow.mapSize.width = 1024;
    keyLight.shadow.mapSize.height = 1024;
    scene.add(keyLight);

    const rimWine = new THREE.DirectionalLight(0xb81f57, 1.65);
    rimWine.position.set(-3.4, 2.8, -2.5);
    scene.add(rimWine);

    const backGold = new THREE.PointLight(0xe2c9a6, 0.9, 12);
    backGold.position.set(1.6, 2.6, -2.2);
    scene.add(backGold);

    // Stage group (for smooth drag rotation)
    const stageGroup = new THREE.Group();
    scene.add(stageGroup);

    // Reflective obsidian pedestal + wine halo rings
    const pedGeo = new THREE.CylinderGeometry(1.12, 1.26, 0.14, 48);
    const pedMat = new THREE.MeshStandardMaterial({ color: 0x10050a, roughness: 0.25, metalness: 0.65 });
    const pedestal = new THREE.Mesh(pedGeo, pedMat);
    pedestal.position.y = -0.07;
    pedestal.receiveShadow = true;
    stageGroup.add(pedestal);

    const ring1 = new THREE.Mesh(
      new THREE.TorusGeometry(1.16, 0.015, 12, 64),
      new THREE.MeshBasicMaterial({ color: 0x99184a, transparent: true, opacity: 0.72 })
    );
    ring1.rotation.x = Math.PI / 2;
    ring1.position.y = 0.005;
    stageGroup.add(ring1);

    const ring2 = new THREE.Mesh(
      new THREE.TorusGeometry(1.48, 0.008, 10, 64),
      new THREE.MeshBasicMaterial({ color: 0xe2c9a6, transparent: true, opacity: 0.28 })
    );
    ring2.rotation.x = Math.PI / 2;
    ring2.position.y = -0.015;
    stageGroup.add(ring2);

    // Secondary soft moving treadmill ribbon dashes when walking/running
    const trackMarks = [];
    for (let i = 0; i < 6; i++) {
      const m = new THREE.Mesh(
        new THREE.BoxGeometry(0.18, 0.008, 0.03),
        new THREE.MeshBasicMaterial({ color: 0xe8d9df, transparent: true, opacity: 0.22 })
      );
      m.position.set(0, 0.004, -0.8 + i * 0.32);
      stageGroup.add(m);
      trackMarks.push(m);
    }

    // Build 3D human character
    const character = new window.MyLearnsCharacter(options.avatarStyle || "wine_blazer");
    character.setState(options.initialState || "walk");
    character.root.position.y = 0.0;
    character.root.rotation.y = options.initialRotationY !== undefined ? options.initialRotationY : 0.32;
    stageGroup.add(character.root);

    // Floating 3D language symbols orbiting softly
    const glyphs = [];
    if (options.showGlyphs !== false) {
      const symbols = ["あ", "한", "é", "ñ", "中", "अ", "த", "ع"];
      symbols.forEach((sym, i) => {
        const sp = createGlyphSprite(sym);
        const angle = (i / symbols.length) * Math.PI * 2;
        const radius = 1.38 + (i % 2) * 0.22;
        const baseY = 0.72 + (i % 3) * 0.42;
        sp.scale.set(0.36, 0.36, 1);
        sp.userData = { angle, radius, baseY, speed: 0.16 + (i % 3) * 0.04 };
        sp.position.set(Math.cos(angle) * radius, baseY, Math.sin(angle) * radius * 0.65);
        scene.add(sp);
        glyphs.push(sp);
      });
    }

    // Subtle drifting ember particles
    const partCount = options.compact ? 26 : 55;
    const positions = new Float32Array(partCount * 3);
    for (let i = 0; i < partCount; i++) {
      positions[i * 3] = (Math.random() - 0.5) * 4.5;
      positions[i * 3 + 1] = Math.random() * 2.8;
      positions[i * 3 + 2] = (Math.random() - 0.5) * 3.2;
    }
    const partGeo = new THREE.BufferGeometry();
    partGeo.setAttribute("position", new THREE.BufferAttribute(positions, 3));
    const partMat = new THREE.PointsMaterial({ color: 0xf4d8e2, size: 0.032, transparent: true, opacity: 0.55 });
    const particles = new THREE.Points(partGeo, partMat);
    scene.add(particles);

    // Drag to rotate & pointer head tracking
    let dragging = false;
    let lastX = 0;
    let targetStageRot = 0;
    let currentStageRot = 0;

    canvas.addEventListener("pointerdown", (e) => {
      dragging = true;
      lastX = e.clientX;
    });
    window.addEventListener("pointerup", () => (dragging = false));
    window.addEventListener("pointermove", (e) => {
      const nx = (e.clientX / window.innerWidth) * 2 - 1;
      const ny = (e.clientY / window.innerHeight) * 2 - 1;
      character.setHeadLook(nx, ny);
      if (dragging) {
        targetStageRot += (e.clientX - lastX) * 0.012;
        lastX = e.clientX;
      }
    });

    // Resize observer
    const onResize = () => {
      const w = canvas.clientWidth;
      const h = canvas.clientHeight;
      if (!w || !h) return;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h, false);
    };
    window.addEventListener("resize", onResize);

    // Render loop
    let last = performance.now();
    let rafId;
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const clock = () => {
      rafId = requestAnimationFrame(clock);
      const now = performance.now();
      const dt = Math.min(0.05, (now - last) / 1000);
      last = now;

      if (!reduced) {
        character.update(dt);
        if (!dragging) {
          targetStageRot += dt * 0.14 * (character.state === "celebrate" ? 2.2 : 0.45);
        }
        currentStageRot += (targetStageRot - currentStageRot) * 0.08;
        stageGroup.rotation.y = currentStageRot;

        // Scroll ground markers to enhance walking/running sensation
        const speed = character.state === "run" ? 1.8 : character.state === "walk" ? 0.72 : 0;
        trackMarks.forEach((m) => {
          m.visible = speed > 0;
          m.position.z -= dt * speed;
          if (m.position.z < -0.95) m.position.z = 0.95;
        });

        // Orbit floating language symbols
        glyphs.forEach((sp, i) => {
          sp.userData.angle += dt * sp.userData.speed;
          const a = sp.userData.angle;
          sp.position.x = Math.cos(a) * sp.userData.radius;
          sp.position.z = Math.sin(a) * sp.userData.radius * 0.58;
          sp.position.y = sp.userData.baseY + Math.sin(now * 0.0014 + i) * 0.12;
        });

        // Rise embers
        const arr = particles.geometry.attributes.position.array;
        const pSpeed = character.state === "celebrate" ? 0.75 : 0.16;
        for (let i = 0; i < partCount; i++) {
          arr[i * 3 + 1] += dt * pSpeed * (0.6 + (i % 4) * 0.2);
          if (arr[i * 3 + 1] > 2.9) arr[i * 3 + 1] = 0.05;
        }
        particles.geometry.attributes.position.needsUpdate = true;
      }

      camera.lookAt(0, options.lookAtY || 1.12, 0);
      renderer.render(scene, camera);
    };
    clock();

    return {
      character,
      setState: (s) => character.setState(s),
      destroy: () => {
        cancelAnimationFrame(rafId);
        window.removeEventListener("resize", onResize);
        renderer.dispose();
      },
    };
  }

  window.MyLearnsStage = { mountStage };
})();

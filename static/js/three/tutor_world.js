/* ==========================================================================
   MyLearns 3D Rigged Character & Interactive Learning World Engine
   Uses Three.js + GLTFLoader + THREE.AnimationMixer with Mixamo Xbot.glb
   Styled in dark wine red (#4B001F), burgundy (#270010), obsidian (#090909),
   and soft ivory/gold accents. Smoothly walks/runs between 6 learning zones
   and layers procedural head/arm gestures for talk, listen, think, wave, ask,
   and celebrate states.
   ========================================================================== */

(function () {
  const WORLD_ZONES = {
    conversation: { id: "conversation", label: "Conversation", x: 0, z: 0, color: 0xb81f57, camOffset: [0, 2.15, 4.4], mood: "wave" },
    vocabulary:   { id: "vocabulary",   label: "Vocabulary",   x: -3.8, z: -2.4, color: 0xe2c9a6, camOffset: [-2.2, 2.1, 1.4], mood: "talk" },
    speaking:     { id: "speaking",     label: "Speaking",     x: 0, z: -4.2, color: 0xc92c67, camOffset: [0.6, 1.95, -0.1], mood: "listen" },
    listening:    { id: "listening",    label: "Listening",    x: 3.8, z: -2.4, color: 0xd8c7cc, camOffset: [2.2, 2.05, 1.4], mood: "listen" },
    grammar:      { id: "grammar",      label: "Grammar",      x: -3.4, z: 2.3, color: 0x8c1545, camOffset: [-1.8, 2.1, 5.7], mood: "think" },
    quiz:         { id: "quiz",         label: "Quiz Arena",   x: 3.4, z: 2.3, color: 0xf2d9b8, camOffset: [1.8, 2.15, 5.7], mood: "ask" },
  };

  function makeTextSprite(text, borderHex = "#e2c9a6") {
    const canvas = document.createElement("canvas");
    canvas.width = 512;
    canvas.height = 128;
    const ctx = canvas.getContext("2d");

    ctx.fillStyle = "rgba(22, 4, 12, 0.84)";
    ctx.strokeStyle = borderHex;
    ctx.lineWidth = 4;
    const r = 36, x = 24, y = 24, w = 464, h = 80;
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.lineTo(x + w - r, y);
    ctx.quadraticCurveTo(x + w, y, x + w, y + r);
    ctx.lineTo(x + w, y + h - r);
    ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    ctx.lineTo(x + r, y + h);
    ctx.quadraticCurveTo(x, y + h, x, y + h - r);
    ctx.lineTo(x, y + r);
    ctx.quadraticCurveTo(x, y, x + r, y);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = "#ffffff";
    ctx.font = "600 38px Outfit, Inter, system-ui, sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(text, canvas.width / 2, canvas.height / 2 + 2);

    const tex = new THREE.CanvasTexture(canvas);
    const mat = new THREE.SpriteMaterial({ map: tex, transparent: true });
    const sp = new THREE.Sprite(mat);
    sp.scale.set(2.1, 0.52, 1);
    return sp;
  }

  class RiggedTutorController {
    constructor(canvasId, options = {}) {
      this.canvas = document.getElementById(canvasId);
      if (!this.canvas || !window.THREE) return;

      this.options = Object.assign({
        modelUrl: "/static/models/Xbot.glb",
        worldMode: false,
        initialState: "idle",
        onZoneArrive: null,
        onLoad: null,
        onStateChange: null,
      }, options);

      this.state = this.options.initialState;
      this.time = 0;
      this.bones = {};
      this.actions = {};
      this.activeAction = null;
      this.mixer = null;
      this.modelRoot = null;
      this.proceduralFallback = null;
      this.moveTarget = null;
      this.currentZoneId = "conversation";
      this.pointer = { x: 0, y: 0 };
      this.camGoal = new THREE.Vector3();
      this.lookGoal = new THREE.Vector3(0, 1.15, 0);
      this.lookCurrent = new THREE.Vector3(0, 1.15, 0);
      this.userYawOffset = 0;
      this.dragging = false;
      this.lastPointerX = 0;
      this.zoneRings = {};
      this.reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

      this._initScene();
      this._buildEnvironment();
      this._loadModel();
      this._bindEvents();
      this._loop();
    }

    _initScene() {
      const w = this.canvas.clientWidth || 640;
      const h = this.canvas.clientHeight || 480;

      this.scene = new THREE.Scene();
      if (this.options.worldMode) {
        this.scene.fog = new THREE.FogExp2(0x130309, 0.055);
      }

      this.camera = new THREE.PerspectiveCamera(40, w / h, 0.1, 100);
      this.camera.position.set(0, this.options.worldMode ? 2.25 : 1.55, this.options.worldMode ? 4.8 : 3.45);
      this.camGoal.copy(this.camera.position);

      this.renderer = new THREE.WebGLRenderer({
        canvas: this.canvas,
        alpha: true,
        antialias: true,
        powerPreference: "high-performance",
      });
      this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      this.renderer.setSize(w, h, false);
      this.renderer.shadowMap.enabled = true;
      this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
      if (THREE.SRGBColorSpace) this.renderer.outputColorSpace = THREE.SRGBColorSpace;

      // Studio three-point dark wine-red & warm ivory lighting
      const hemi = new THREE.HemisphereLight(0xf6eaee, 0x2a0212, 0.95);
      this.scene.add(hemi);

      const key = new THREE.DirectionalLight(0xfff4ee, 2.0);
      key.position.set(4, 7, 5);
      key.castShadow = true;
      key.shadow.mapSize.width = 1024;
      key.shadow.mapSize.height = 1024;
      key.shadow.camera.near = 0.5;
      key.shadow.camera.far = 24;
      const d = 7;
      key.shadow.camera.left = -d;
      key.shadow.camera.right = d;
      key.shadow.camera.top = d;
      key.shadow.camera.bottom = -d;
      this.scene.add(key);

      const wineRim = new THREE.DirectionalLight(0xc21e5b, 1.85);
      wineRim.position.set(-5, 4, -4);
      this.scene.add(wineRim);

      this.speechHaloLight = new THREE.PointLight(0xe2c9a6, 1.1, 8);
      this.speechHaloLight.position.set(0, 1.8, 1.2);
      this.scene.add(this.speechHaloLight);

      this.actorPivot = new THREE.Group();
      this.scene.add(this.actorPivot);
    }

    _buildEnvironment() {
      if (this.options.worldMode) {
        // Grand circular dark burgundy amphitheater floor
        const floor = new THREE.Mesh(
          new THREE.CylinderGeometry(8.5, 9.0, 0.25, 64),
          new THREE.MeshStandardMaterial({ color: 0x12040a, roughness: 0.34, metalness: 0.55 })
        );
        floor.position.y = -0.125;
        floor.receiveShadow = true;
        this.scene.add(floor);

        // Outer luminous wine horizon ring
        const outerRing = new THREE.Mesh(
          new THREE.TorusGeometry(6.8, 0.04, 12, 96),
          new THREE.MeshBasicMaterial({ color: 0x7a0d38, transparent: true, opacity: 0.65 })
        );
        outerRing.rotation.x = Math.PI / 2;
        outerRing.position.y = 0.02;
        this.scene.add(outerRing);

        // Build all 6 interactive learning destinations
        Object.values(WORLD_ZONES).forEach((z) => {
          const group = new THREE.Group();
          group.position.set(z.x, 0, z.z);

          const disc = new THREE.Mesh(
            new THREE.CylinderGeometry(1.05, 1.18, 0.08, 40),
            new THREE.MeshStandardMaterial({ color: 0x220411, roughness: 0.35, metalness: 0.62 })
          );
          disc.position.y = 0.04;
          disc.receiveShadow = true;
          group.add(disc);

          const ring = new THREE.Mesh(
            new THREE.TorusGeometry(1.08, 0.028, 12, 48),
            new THREE.MeshBasicMaterial({ color: z.color, transparent: true, opacity: 0.85 })
          );
          ring.rotation.x = Math.PI / 2;
          ring.position.y = 0.085;
          group.add(ring);
          this.zoneRings[z.id] = ring;

          if (z.id !== "conversation") {
            // Subtle architectural wine-glass arch pillar
            const arch = new THREE.Mesh(
              new THREE.TorusGeometry(0.95, 0.035, 10, 40, Math.PI),
              new THREE.MeshStandardMaterial({ color: z.color, emissive: z.color, emissiveIntensity: 0.25, metalness: 0.7, roughness: 0.2 })
            );
            arch.position.set(0, 0.08, -0.55);
            group.add(arch);

            const sprite = makeTextSprite(z.label, "#" + z.color.toString(16).padStart(6, "0"));
            sprite.position.set(0, 1.55, -0.55);
            group.add(sprite);
          }

          // Clickable raycast zone metadata
          disc.userData = { zoneId: z.id };
          this.scene.add(group);
        });
      } else {
        // Compact hero / widget pedestal
        const ped = new THREE.Mesh(
          new THREE.CylinderGeometry(1.1, 1.25, 0.14, 48),
          new THREE.MeshStandardMaterial({ color: 0x12050a, roughness: 0.26, metalness: 0.68 })
        );
        ped.position.y = -0.07;
        ped.receiveShadow = true;
        this.scene.add(ped);

        this.localHalo = new THREE.Mesh(
          new THREE.TorusGeometry(1.15, 0.02, 12, 64),
          new THREE.MeshBasicMaterial({ color: 0xa61d52, transparent: true, opacity: 0.82 })
        );
        this.localHalo.rotation.x = Math.PI / 2;
        this.localHalo.position.y = 0.01;
        this.scene.add(this.localHalo);
      }

      // Atmospheric floating embers
      const count = this.options.worldMode ? 120 : 48;
      const pts = new Float32Array(count * 3);
      for (let i = 0; i < count; i++) {
        pts[i * 3] = (Math.random() - 0.5) * (this.options.worldMode ? 14 : 4.5);
        pts[i * 3 + 1] = Math.random() * 3.8 + 0.15;
        pts[i * 3 + 2] = (Math.random() - 0.5) * (this.options.worldMode ? 12 : 3.5);
      }
      const pGeo = new THREE.BufferGeometry();
      pGeo.setAttribute("position", new THREE.BufferAttribute(pts, 3));
      const pMat = new THREE.PointsMaterial({ color: 0xf4d8e2, size: 0.045, transparent: true, opacity: 0.58 });
      this.particles = new THREE.Points(pGeo, pMat);
      this.scene.add(this.particles);
    }

    _loadModel() {
      if (!THREE.GLTFLoader) {
        this._mountProceduralFallback();
        return;
      }

      const loader = new THREE.GLTFLoader();
      loader.load(
        this.options.modelUrl,
        (gltf) => {
          this.modelRoot = gltf.scene;
          this.modelRoot.traverse((obj) => {
            if (obj.isMesh) {
              obj.castShadow = true;
              obj.receiveShadow = true;
              obj.frustumCulled = false;
              // Restyle Xbot meshes into MyLearns luxury dark wine-red & obsidian couture armor.
              // IMPORTANT: skinning: true is required in Three.js r128 when replacing a SkinnedMesh material.
              const name = (obj.name || "").toLowerCase();
              const isJoint = name.includes("joint") || name.includes("mesh_1") || name.includes("001");
              obj.material = new THREE.MeshStandardMaterial({
                color: isJoint ? 0x2b151e : 0x8a0f40,
                metalness: isJoint ? 0.65 : 0.35,
                roughness: isJoint ? 0.32 : 0.38,
                emissive: isJoint ? 0x1a060e : 0x2d0314,
                emissiveIntensity: 0.45,
                skinning: Boolean(obj.isSkinnedMesh),
              });
            }
            if (obj.isBone) {
              this.bones[obj.name] = obj;
            }
          });

          this.actorPivot.add(this.modelRoot);

          // Set up AnimationMixer with all native skeletal clips
          this.mixer = new THREE.AnimationMixer(this.modelRoot);
          (gltf.animations || []).forEach((clip) => {
            this.actions[clip.name.toLowerCase()] = this.mixer.clipAction(clip);
          });

          // Apply initial animation
          this.setState(this.options.initialState || "idle");
          this.options.onLoad && this.options.onLoad({ clips: Object.keys(this.actions), rigged: true });
        },
        undefined,
        () => {
          this._mountProceduralFallback();
        }
      );
    }

    _mountProceduralFallback() {
      if (window.MyLearnsCharacter) {
        this.proceduralFallback = new window.MyLearnsCharacter("wine_blazer");
        this.actorPivot.add(this.proceduralFallback.root);
        this.setState(this.options.initialState || "idle");
        this.options.onLoad && this.options.onLoad({ clips: ["idle", "walk", "run", "wave", "celebrate"], rigged: false });
      }
    }

    _playClip(clipName, fade = 0.28, loopOnce = false) {
      if (!this.mixer) return false;
      const next = this.actions[clipName.toLowerCase()];
      if (!next) return false;
      if (this.activeAction === next && !loopOnce) return true;

      next.reset();
      if (loopOnce) {
        next.setLoop(THREE.LoopOnce, 1);
        next.clampWhenFinished = false;
      } else {
        next.setLoop(THREE.LoopRepeat, Infinity);
      }
      next.enabled = true;
      next.setEffectiveWeight(1);
      if (this.activeAction) {
        this.activeAction.crossFadeTo(next, fade, true);
      }
      next.play();
      this.activeAction = next;
      return true;
    }

    setState(mode) {
      this.state = mode;
      this.options.onStateChange && this.options.onStateChange(mode);

      if (this.proceduralFallback) {
        const map = { talk: "wave", listen: "idle", think: "idle", ask: "wave", celebrate: "celebrate", wave: "wave", walk: "walk", run: "run", headShake: "idle" };
        this.proceduralFallback.setState(map[mode] || "idle");
        return;
      }

      if (!this.mixer) return;
      if (mode === "walk") this._playClip("walk", 0.25);
      else if (mode === "run") this._playClip("run", 0.2);
      else if (mode === "headShake") this._playClip("headshake", 0.2);
      else if (mode === "celebrate") this._playClip("agree", 0.2);
      else if (mode === "think") this._playClip("sneak_pose", 0.35);
      else this._playClip("idle", 0.3);
    }

    goToZone(zoneId, sprint = false) {
      const z = WORLD_ZONES[zoneId];
      if (!z || !this.options.worldMode) return;
      this.currentZoneId = zoneId;
      this.moveTarget = { x: z.x, z: z.z, zone: z, speed: sprint ? 3.8 : 2.15 };
      this.setState(sprint ? "run" : "walk");

      // Highlight destination ring
      Object.entries(this.zoneRings).forEach(([id, ring]) => {
        ring.scale.setScalar(id === zoneId ? 1.12 : 1.0);
      });
    }

    _applyProceduralOverlays(dt) {
      const t = this.time;
      const b = this.bones;
      const head = b["mixamorig:Head"];
      const neck = b["mixamorig:Neck"];
      const rArm = b["mixamorig:RightArm"];
      const rFore = b["mixamorig:RightForeArm"];
      const lArm = b["mixamorig:LeftArm"];
      const lFore = b["mixamorig:LeftForeArm"];

      // Subtle pointer-follow head look on idle/talk/listen/ask
      if (head && ["idle", "talk", "listen", "ask", "wave"].includes(this.state)) {
        head.rotation.y += (this.pointer.x * 0.28 - head.rotation.y * 0.25) * 0.14;
      }

      if (this.state === "talk") {
        if (head) head.rotation.x += Math.sin(t * 6.2) * 0.08;
        if (rArm) { rArm.rotation.z -= 0.38; rArm.rotation.x += 0.22 + Math.sin(t * 4.2) * 0.12; }
        if (rFore) { rFore.rotation.x -= 0.62 + Math.sin(t * 5.1) * 0.15; }
        if (lArm) { lArm.rotation.z += 0.28; lArm.rotation.x += Math.cos(t * 3.6) * 0.1; }
        if (lFore) { lFore.rotation.x -= 0.48; }
      } else if (this.state === "listen") {
        if (head) { head.rotation.z += 0.14 + Math.sin(t * 1.9) * 0.04; head.rotation.x += Math.sin(t * 2.4) * 0.06; }
        if (neck) { neck.rotation.x += 0.08; }
      } else if (this.state === "think") {
        if (rArm) { rArm.rotation.x -= 0.95; rArm.rotation.z += 0.35; }
        if (rFore) { rFore.rotation.x -= 1.45; }
        if (head) { head.rotation.z -= 0.16; head.rotation.x += 0.12; }
      } else if (this.state === "wave") {
        if (rArm) { rArm.rotation.z -= 1.45; rArm.rotation.x += -0.15; }
        if (rFore) { rFore.rotation.z -= 0.55 + Math.sin(t * 8.5) * 0.35; }
      } else if (this.state === "ask") {
        if (lArm) { lArm.rotation.z += 0.68; lArm.rotation.x += 0.25; }
        if (lFore) { lFore.rotation.x -= 0.62; }
        if (rArm) { rArm.rotation.z -= 0.52; }
        if (head) { head.rotation.z += 0.12; }
      } else if (this.state === "celebrate") {
        if (rArm) { rArm.rotation.z -= 1.65 + Math.sin(t * 7.5) * 0.18; }
        if (lArm) { lArm.rotation.z += 1.65 - Math.sin(t * 7.5) * 0.18; }
        if (rFore) { rFore.rotation.x -= 0.25; }
        if (lFore) { lFore.rotation.x -= 0.25; }
        if (this.modelRoot) {
          this.modelRoot.position.y = Math.abs(Math.sin(t * 6.2)) * 0.18;
        }
      } else if (this.modelRoot) {
        this.modelRoot.position.y += (0 - this.modelRoot.position.y) * 0.15;
      }

      // Pulse speech halo light when speaking or listening
      if (this.speechHaloLight) {
        const targetInt = this.state === "talk" ? 1.8 + Math.sin(t * 10) * 0.5 : this.state === "celebrate" ? 2.2 : 0.9;
        this.speechHaloLight.intensity += (targetInt - this.speechHaloLight.intensity) * 0.12;
        this.speechHaloLight.color.setHex(this.state === "listen" ? 0xffffff : this.state === "celebrate" ? 0xf5deb3 : 0xd6336c);
      }
    }

    _bindEvents() {
      const raycaster = new THREE.Raycaster();
      const mouse = new THREE.Vector2();

      this.canvas.addEventListener("pointerdown", (e) => {
        this.dragging = true;
        this.lastPointerX = e.clientX;
        this.downX = e.clientX;
        this.downY = e.clientY;
      });

      window.addEventListener("pointerup", (e) => {
        if (this.dragging && this.options.worldMode) {
          const moved = Math.hypot(e.clientX - (this.downX || 0), e.clientY - (this.downY || 0));
          if (moved < 6) {
            const rect = this.canvas.getBoundingClientRect();
            mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
            mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
            raycaster.setFromCamera(mouse, this.camera);
            const hits = raycaster.intersectObjects(this.scene.children, true);
            const zoneHit = hits.find((h) => h.object.userData && h.object.userData.zoneId);
            if (zoneHit) {
              this.goToZone(zoneHit.object.userData.zoneId, false);
            }
          }
        }
        this.dragging = false;
      });

      window.addEventListener("pointermove", (e) => {
        this.pointer.x = (e.clientX / window.innerWidth) * 2 - 1;
        this.pointer.y = (e.clientY / window.innerHeight) * 2 - 1;
        if (this.dragging) {
          this.userYawOffset += (e.clientX - this.lastPointerX) * 0.008;
          this.lastPointerX = e.clientX;
        }
      });

      this._onResize = () => {
        const w = this.canvas.clientWidth;
        const h = this.canvas.clientHeight;
        if (!w || !h) return;
        this.camera.aspect = w / h;
        this.camera.updateProjectionMatrix();
        this.renderer.setSize(w, h, false);
      };
      window.addEventListener("resize", this._onResize);
    }

    _loop() {
      this._raf = requestAnimationFrame(() => this._loop());
      const now = performance.now();
      const dt = Math.min(0.05, (now - (this._last || now)) / 1000);
      this._last = now;
      this.time += dt;

      if (!this.reduced) {
        if (this.mixer) this.mixer.update(dt);
        if (this.proceduralFallback) this.proceduralFallback.update(dt);

        // Smooth walking/running locomotion across 3D world zones
        if (this.moveTarget && this.options.worldMode) {
          const dx = this.moveTarget.x - this.actorPivot.position.x;
          const dz = this.moveTarget.z - this.actorPivot.position.z;
          const dist = Math.hypot(dx, dz);
          if (dist < 0.18) {
            const arrived = this.moveTarget.zone;
            this.moveTarget = null;
            this.setState(arrived.mood || "wave");
            this.options.onZoneArrive && this.options.onZoneArrive(arrived);
          } else {
            const step = Math.min(dist, dt * this.moveTarget.speed);
            this.actorPivot.position.x += (dx / dist) * step;
            this.actorPivot.position.z += (dz / dist) * step;
            const targetAngle = Math.atan2(dx, dz);
            let diff = targetAngle - this.actorPivot.rotation.y;
            while (diff > Math.PI) diff -= Math.PI * 2;
            while (diff < -Math.PI) diff += Math.PI * 2;
            this.actorPivot.rotation.y += diff * 0.12;
          }
        } else if (!this.options.worldMode && !this.dragging) {
          this.actorPivot.rotation.y = this.userYawOffset * 0.8 + Math.sin(this.time * 0.45) * 0.18;
        }

        // Layer skeletal procedural gestures AFTER mixer update
        this._applyProceduralOverlays(dt);

        // Smooth camera tracking
        if (this.options.worldMode) {
          const z = WORLD_ZONES[this.currentZoneId] || WORLD_ZONES.conversation;
          const ox = z.camOffset[0] + Math.sin(this.userYawOffset) * 1.4;
          const oz = z.camOffset[2] + (Math.cos(this.userYawOffset) - 1) * 0.9;
          this.camGoal.set(ox, z.camOffset[1], oz);
          this.lookGoal.set(this.actorPivot.position.x, 1.15, this.actorPivot.position.z);
        } else {
          this.lookGoal.set(0, 1.02, 0);
        }
        this.camera.position.lerp(this.camGoal, 0.055);
        this.lookCurrent.lerp(this.lookGoal, 0.08);
        this.camera.lookAt(this.lookCurrent);

        // Gentle particle drift
        if (this.particles) {
          const arr = this.particles.geometry.attributes.position.array;
          const spd = this.state === "celebrate" ? 0.85 : 0.14;
          for (let i = 0; i < arr.length / 3; i++) {
            arr[i * 3 + 1] += dt * spd * (0.6 + (i % 4) * 0.18);
            if (arr[i * 3 + 1] > 4.0) arr[i * 3 + 1] = 0.15;
          }
          this.particles.geometry.attributes.position.needsUpdate = true;
        }
      }

      this.renderer.render(this.scene, this.camera);
    }

    destroy() {
      cancelAnimationFrame(this._raf);
      window.removeEventListener("resize", this._onResize);
      this.renderer && this.renderer.dispose();
    }
  }

  window.MyLearnsRiggedTutor = { RiggedTutorController, WORLD_ZONES };
})();

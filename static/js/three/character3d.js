/* ==========================================================================
   MyLearns Articulated 3D Human Character Engine (Three.js)
   Supports realistic walk, run, wave, celebrate, and idle biomechanics
   with configurable luxury outfit styles and flowing scarf dynamics.
   ========================================================================== */

(function () {
  const OUTFIT_PALETTES = {
    wine_blazer: { jacket: 0x5d0629, pants: 0x151114, boots: 0x0b080a, scarf: 0x921849, trim: 0xe2c9a6, skin: 0xd9a88e, hair: 0x180f12 },
    obsidian_runner: { jacket: 0x1b1619, pants: 0x0d0a0c, boots: 0x4b001f, scarf: 0xb81f57, trim: 0xffffff, skin: 0xc99377, hair: 0x120d0e },
    burgundy_scholar: { jacket: 0x3b0419, pants: 0x20191d, boots: 0x120c0f, scarf: 0xe2c9a6, trim: 0xd8c7cc, skin: 0xe2b69e, hair: 0x291a16 },
    ivory_envoy: { jacket: 0xeee6e9, pants: 0x211419, boots: 0x4b001f, scarf: 0x6b0830, trim: 0xc8a97e, skin: 0xd19a7c, hair: 0x1a1314 },
  };

  class MyLearnsCharacter {
    constructor(style = "wine_blazer") {
      this.palette = OUTFIT_PALETTES[style] || OUTFIT_PALETTES.wine_blazer;
      this.root = new THREE.Group();
      this.state = "walk";
      this.time = 0;
      this.headLook = { x: 0, y: 0 };
      this.scarfSegments = [];
      this._buildMaterials();
      this._buildSkeleton();
    }

    _buildMaterials() {
      const p = this.palette;
      this.matSkin = new THREE.MeshStandardMaterial({ color: p.skin, roughness: 0.48, metalness: 0.04 });
      this.matHair = new THREE.MeshStandardMaterial({ color: p.hair, roughness: 0.38, metalness: 0.12 });
      this.matJacket = new THREE.MeshStandardMaterial({ color: p.jacket, roughness: 0.42, metalness: 0.18 });
      this.matPants = new THREE.MeshStandardMaterial({ color: p.pants, roughness: 0.62, metalness: 0.08 });
      this.matBoots = new THREE.MeshStandardMaterial({ color: p.boots, roughness: 0.28, metalness: 0.35 });
      this.matScarf = new THREE.MeshStandardMaterial({ color: p.scarf, roughness: 0.5, metalness: 0.14, side: THREE.DoubleSide });
      this.matTrim = new THREE.MeshStandardMaterial({ color: p.trim, roughness: 0.25, metalness: 0.72 });
      this.matEye = new THREE.MeshStandardMaterial({ color: 0x110b0e, roughness: 0.12, metalness: 0.2 });
      this.matEyeWhite = new THREE.MeshStandardMaterial({ color: 0xf6f0f2, roughness: 0.2 });
      this.matSole = new THREE.MeshStandardMaterial({ color: 0xe8d9df, roughness: 0.4 });
    }

    _capsule(radius, length, mat) {
      if (THREE.CapsuleGeometry) {
        return new THREE.Mesh(new THREE.CapsuleGeometry(radius, length, 8, 16), mat);
      }
      return new THREE.Mesh(new THREE.CylinderGeometry(radius, radius * 0.9, length + radius * 1.4, 14), mat);
    }

    _buildSkeleton() {
      // Hips / pelvis root so vertical bounce drives whole body cleanly
      this.pelvis = new THREE.Group();
      this.pelvis.position.set(0, 1.02, 0);
      this.root.add(this.pelvis);

      const hipMesh = new THREE.Mesh(new THREE.CylinderGeometry(0.165, 0.155, 0.19, 18), this.matPants);
      hipMesh.scale.set(1.12, 1, 0.78);
      hipMesh.castShadow = true;
      this.pelvis.add(hipMesh);

      // Tailored belt + metallic buckle accent
      const belt = new THREE.Mesh(new THREE.TorusGeometry(0.162, 0.022, 10, 28), this.matBoots);
      belt.rotation.x = Math.PI / 2;
      belt.scale.set(1.12, 0.78, 1);
      belt.position.y = 0.075;
      this.pelvis.add(belt);
      const buckle = new THREE.Mesh(new THREE.BoxGeometry(0.065, 0.045, 0.025), this.matTrim);
      buckle.position.set(0, 0.075, 0.13);
      this.pelvis.add(buckle);

      // Spine & sculpted torso
      this.spine = new THREE.Group();
      this.spine.position.set(0, 0.09, 0);
      this.pelvis.add(this.spine);

      const torsoGeo = new THREE.CylinderGeometry(0.21, 0.15, 0.56, 20);
      const torso = new THREE.Mesh(torsoGeo, this.matJacket);
      torso.scale.set(1.14, 1, 0.72);
      torso.position.y = 0.28;
      torso.castShadow = true;
      this.spine.add(torso);

      // Structured jacket lapels & inner ivory shirt strip
      const shirtStrip = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.42, 0.04), new THREE.MeshStandardMaterial({ color: 0xf4eef0, roughness: 0.55 }));
      shirtStrip.position.set(0, 0.34, 0.132);
      this.spine.add(shirtStrip);

      const lapelL = new THREE.Mesh(new THREE.BoxGeometry(0.055, 0.32, 0.045), this.matTrim);
      lapelL.position.set(-0.07, 0.38, 0.138);
      lapelL.rotation.z = -0.18;
      this.spine.add(lapelL);
      const lapelR = lapelL.clone();
      lapelR.position.x = 0.07;
      lapelR.rotation.z = 0.18;
      this.spine.add(lapelR);

      // Chest / shoulders curve
      const chest = new THREE.Mesh(new THREE.SphereGeometry(0.22, 20, 14), this.matJacket);
      chest.scale.set(1.18, 0.52, 0.72);
      chest.position.y = 0.53;
      chest.castShadow = true;
      this.spine.add(chest);

      // Flowing luxury scarf collar + trailing segments
      const collar = new THREE.Mesh(new THREE.TorusGeometry(0.115, 0.036, 12, 24), this.matScarf);
      collar.rotation.x = Math.PI / 2 - 0.1;
      collar.position.set(0, 0.61, 0.01);
      collar.castShadow = true;
      this.spine.add(collar);

      this.scarfRoot = new THREE.Group();
      this.scarfRoot.position.set(0.05, 0.59, -0.11);
      this.spine.add(this.scarfRoot);
      let parentSeg = this.scarfRoot;
      for (let i = 0; i < 4; i++) {
        const segGroup = new THREE.Group();
        segGroup.position.set(0, i === 0 ? 0 : -0.13, i === 0 ? 0 : -0.035);
        const w = 0.11 - i * 0.014;
        const segMesh = new THREE.Mesh(new THREE.BoxGeometry(w, 0.145, 0.022), this.matScarf);
        segMesh.position.y = -0.065;
        segMesh.castShadow = true;
        segGroup.add(segMesh);
        parentSeg.add(segGroup);
        this.scarfSegments.push(segGroup);
        parentSeg = segGroup;
      }

      // Neck & sculpted Head
      this.neck = new THREE.Group();
      this.neck.position.set(0, 0.61, 0.01);
      this.spine.add(this.neck);
      const neckMesh = new THREE.Mesh(new THREE.CylinderGeometry(0.062, 0.072, 0.12, 14), this.matSkin);
      neckMesh.position.y = 0.05;
      this.neck.add(neckMesh);

      this.head = new THREE.Group();
      this.head.position.set(0, 0.14, 0.01);
      this.neck.add(this.head);

      const cranium = new THREE.Mesh(new THREE.SphereGeometry(0.148, 24, 20), this.matSkin);
      cranium.scale.set(0.92, 1.09, 0.98);
      cranium.position.y = 0.13;
      cranium.castShadow = true;
      this.head.add(cranium);

      // Subtle chin contour
      const chin = new THREE.Mesh(new THREE.SphereGeometry(0.088, 16, 12), this.matSkin);
      chin.scale.set(0.96, 0.8, 0.9);
      chin.position.set(0, 0.038, 0.04);
      this.head.add(chin);

      // Nose bridge
      const nose = new THREE.Mesh(new THREE.ConeGeometry(0.022, 0.055, 8), this.matSkin);
      nose.rotation.x = Math.PI / 2 - 0.18;
      nose.position.set(0, 0.115, 0.145);
      this.head.add(nose);

      // Eyes + brows
      [-0.052, 0.052].forEach((ex) => {
        const sclera = new THREE.Mesh(new THREE.SphereGeometry(0.023, 12, 10), this.matEyeWhite);
        sclera.scale.set(1.15, 0.85, 0.55);
        sclera.position.set(ex, 0.142, 0.128);
        this.head.add(sclera);

        const pupil = new THREE.Mesh(new THREE.SphereGeometry(0.013, 10, 10), this.matEye);
        pupil.position.set(ex, 0.142, 0.14);
        this.head.add(pupil);

        const brow = new THREE.Mesh(new THREE.BoxGeometry(0.048, 0.011, 0.015), this.matHair);
        brow.position.set(ex, 0.175, 0.13);
        brow.rotation.z = ex < 0 ? 0.08 : -0.08;
        this.head.add(brow);
      });

      // Subtle smile
      const smile = new THREE.Mesh(new THREE.TorusGeometry(0.034, 0.006, 8, 16, Math.PI), new THREE.MeshStandardMaterial({ color: 0x8f4646, roughness: 0.5 }));
      smile.rotation.z = Math.PI;
      smile.position.set(0, 0.072, 0.132);
      this.head.add(smile);

      // Ears
      [-0.135, 0.135].forEach((ex) => {
        const ear = new THREE.Mesh(new THREE.SphereGeometry(0.028, 10, 10), this.matSkin);
        ear.scale.set(0.55, 1.1, 0.8);
        ear.position.set(ex, 0.13, 0);
        this.head.add(ear);
      });

      // Stylized swept hair crown
      const hairCap = new THREE.Mesh(new THREE.SphereGeometry(0.158, 24, 18, 0, Math.PI * 2, 0, Math.PI * 0.62), this.matHair);
      hairCap.scale.set(0.95, 1.06, 1.02);
      hairCap.position.set(0, 0.152, -0.012);
      hairCap.rotation.x = -0.18;
      hairCap.castShadow = true;
      this.head.add(hairCap);

      const hairWave = new THREE.Mesh(new THREE.SphereGeometry(0.095, 16, 12), this.matHair);
      hairWave.scale.set(1.28, 0.56, 0.92);
      hairWave.position.set(-0.02, 0.275, 0.055);
      hairWave.rotation.z = 0.22;
      this.head.add(hairWave);

      const hairBack = new THREE.Mesh(new THREE.SphereGeometry(0.135, 16, 14), this.matHair);
      hairBack.scale.set(0.92, 0.96, 0.82);
      hairBack.position.set(0, 0.115, -0.085);
      this.head.add(hairBack);

      // Arms
      this.armL = this._buildArm(-1);
      this.armR = this._buildArm(1);
      this.spine.add(this.armL.shoulder);
      this.spine.add(this.armR.shoulder);

      // Legs
      this.legL = this._buildLeg(-1);
      this.legR = this._buildLeg(1);
      this.pelvis.add(this.legL.hip);
      this.pelvis.add(this.legR.hip);
    }

    _buildArm(side) {
      const shoulder = new THREE.Group();
      shoulder.position.set(side * 0.265, 0.525, 0);

      const shoulderCap = new THREE.Mesh(new THREE.SphereGeometry(0.078, 14, 12), this.matJacket);
      shoulderCap.castShadow = true;
      shoulder.add(shoulderCap);

      const upper = this._capsule(0.058, 0.24, this.matJacket);
      upper.position.y = -0.17;
      upper.castShadow = true;
      shoulder.add(upper);

      const elbow = new THREE.Group();
      elbow.position.y = -0.31;
      shoulder.add(elbow);

      const forearm = this._capsule(0.048, 0.22, this.matJacket);
      forearm.position.y = -0.15;
      forearm.castShadow = true;
      elbow.add(forearm);

      const cuff = new THREE.Mesh(new THREE.CylinderGeometry(0.047, 0.049, 0.03, 12), this.matTrim);
      cuff.position.y = -0.27;
      elbow.add(cuff);

      const hand = new THREE.Mesh(new THREE.SphereGeometry(0.048, 12, 10), this.matSkin);
      hand.scale.set(0.88, 1.25, 0.65);
      hand.position.y = -0.325;
      elbow.add(hand);

      return { shoulder, elbow };
    }

    _buildLeg(side) {
      const hip = new THREE.Group();
      hip.position.set(side * 0.105, -0.06, 0);

      const thigh = this._capsule(0.078, 0.34, this.matPants);
      thigh.position.y = -0.22;
      thigh.castShadow = true;
      hip.add(thigh);

      const knee = new THREE.Group();
      knee.position.y = -0.45;
      hip.add(knee);

      const calf = this._capsule(0.06, 0.33, this.matPants);
      calf.position.y = -0.21;
      calf.castShadow = true;
      knee.add(calf);

      const ankle = new THREE.Group();
      ankle.position.y = -0.43;
      knee.add(ankle);

      const bootBody = new THREE.Mesh(new THREE.BoxGeometry(0.115, 0.095, 0.23), this.matBoots);
      bootBody.position.set(0, -0.025, 0.055);
      bootBody.castShadow = true;
      ankle.add(bootBody);

      const toe = new THREE.Mesh(new THREE.SphereGeometry(0.058, 12, 10), this.matBoots);
      toe.scale.set(0.98, 0.72, 1.1);
      toe.position.set(0, -0.03, 0.155);
      ankle.add(toe);

      const sole = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.024, 0.255), this.matSole);
      sole.position.set(0, -0.078, 0.062);
      ankle.add(sole);

      return { hip, knee, ankle };
    }

    setState(newState) {
      this.state = newState;
    }

    setHeadLook(nx, ny) {
      this.headLook.x = nx;
      this.headLook.y = ny;
    }

    update(dt) {
      this.time += dt;
      const t = this.time;

      // Reset subtle baseline
      this.spine.rotation.set(0, 0, 0);
      this.pelvis.rotation.set(0, 0, 0);

      if (this.state === "walk") {
        const w = t * 5.2;
        const swing = Math.sin(w);
        this.pelvis.position.y = 1.02 + Math.abs(Math.cos(w)) * 0.042;
        this.pelvis.rotation.y = Math.sin(w) * 0.08;
        this.pelvis.rotation.z = Math.cos(w) * 0.025;
        this.spine.rotation.x = 0.07;
        this.spine.rotation.y = -Math.sin(w) * 0.1;

        this.legL.hip.rotation.x = swing * 0.56;
        this.legR.hip.rotation.x = -swing * 0.56;
        this.legL.knee.rotation.x = Math.max(0, -Math.sin(w + 0.6)) * 0.7;
        this.legR.knee.rotation.x = Math.max(0, Math.sin(w + 0.6)) * 0.7;
        this.legL.ankle.rotation.x = -this.legL.hip.rotation.x * 0.35;
        this.legR.ankle.rotation.x = -this.legR.hip.rotation.x * 0.35;

        this.armL.shoulder.rotation.set(-swing * 0.48, 0, -0.09);
        this.armR.shoulder.rotation.set(swing * 0.48, 0, 0.09);
        this.armL.elbow.rotation.x = -0.25 - Math.max(0, swing) * 0.3;
        this.armR.elbow.rotation.x = -0.25 - Math.max(0, -swing) * 0.3;

        this._animateScarf(t, 0.25, 0.12);
      } else if (this.state === "run") {
        const r = t * 9.8;
        const swing = Math.sin(r);
        this.pelvis.position.y = 1.0 + Math.abs(Math.sin(r)) * 0.11;
        this.pelvis.rotation.y = swing * 0.14;
        this.spine.rotation.x = 0.28;
        this.spine.rotation.y = -swing * 0.18;

        this.legL.hip.rotation.x = swing * 0.92;
        this.legR.hip.rotation.x = -swing * 0.92;
        this.legL.knee.rotation.x = Math.max(0.08, -Math.sin(r + 0.45)) * 1.18;
        this.legR.knee.rotation.x = Math.max(0.08, Math.sin(r + 0.45)) * 1.18;
        this.legL.ankle.rotation.x = -0.22 + Math.cos(r) * 0.25;
        this.legR.ankle.rotation.x = -0.22 - Math.cos(r) * 0.25;

        this.armL.shoulder.rotation.set(-swing * 0.95, 0, -0.14);
        this.armR.shoulder.rotation.set(swing * 0.95, 0, 0.14);
        this.armL.elbow.rotation.x = -1.15;
        this.armR.elbow.rotation.x = -1.15;

        this._animateScarf(t * 1.7, 0.85, 0.22);
      } else if (this.state === "wave") {
        const b = t * 2.4;
        this.pelvis.position.y = 1.02 + Math.sin(b) * 0.018;
        this.spine.rotation.z = -0.05;
        this.spine.rotation.y = 0.12;
        this.legL.hip.rotation.x = -0.05;
        this.legR.hip.rotation.x = 0.06;
        this.legL.knee.rotation.x = 0.08;
        this.legR.knee.rotation.x = 0.04;
        this.armL.shoulder.rotation.set(0.08, 0, -0.14);
        this.armL.elbow.rotation.x = -0.2;
        this.armR.shoulder.rotation.set(-0.2, 0, 2.35 + Math.sin(t * 7.5) * 0.22);
        this.armR.elbow.rotation.x = -0.55;
        this._animateScarf(t * 0.8, 0.16, 0.07);
      } else if (this.state === "celebrate") {
        const c = t * 6.5;
        this.pelvis.position.y = 1.03 + Math.abs(Math.sin(c)) * 0.16;
        this.spine.rotation.x = -0.08;
        this.legL.hip.rotation.x = -0.16 + Math.sin(c) * 0.16;
        this.legR.hip.rotation.x = 0.14 - Math.sin(c) * 0.16;
        this.legL.knee.rotation.x = Math.abs(Math.cos(c)) * 0.25;
        this.legR.knee.rotation.x = Math.abs(Math.sin(c)) * 0.25;
        this.armL.shoulder.rotation.set(-0.2, 0, -2.55 + Math.sin(c) * 0.18);
        this.armR.shoulder.rotation.set(-0.2, 0, 2.55 - Math.sin(c) * 0.18);
        this.armL.elbow.rotation.x = -0.35;
        this.armR.elbow.rotation.x = -0.35;
        this._animateScarf(t * 1.5, 0.55, 0.2);
      } else {
        // idle breathing
        const b = t * 2.0;
        this.pelvis.position.y = 1.02 + Math.sin(b) * 0.015;
        this.spine.rotation.x = Math.sin(b) * 0.02;
        this.legL.hip.rotation.x = -0.03;
        this.legR.hip.rotation.x = 0.03;
        this.legL.knee.rotation.x = 0.04;
        this.legR.knee.rotation.x = 0.04;
        this.armL.shoulder.rotation.set(0.05, 0, -0.11);
        this.armR.shoulder.rotation.set(-0.04, 0, 0.11);
        this.armL.elbow.rotation.x = -0.18;
        this.armR.elbow.rotation.x = -0.18;
        this._animateScarf(t * 0.7, 0.12, 0.05);
      }

      // Smooth pointer-based head look
      const targetY = this.headLook.x * 0.34;
      const targetX = this.headLook.y * 0.16;
      this.head.rotation.y += (targetY - this.head.rotation.y) * 0.08;
      this.head.rotation.x += (targetX - this.head.rotation.x) * 0.08;
    }

    _animateScarf(t, baseLift, amp) {
      this.scarfSegments.forEach((seg, idx) => {
        seg.rotation.x = baseLift + Math.sin(t * 4.5 - idx * 0.7) * amp;
        seg.rotation.z = Math.cos(t * 3.1 - idx * 0.5) * (amp * 0.45);
      });
    }
  }

  window.MyLearnsCharacter = MyLearnsCharacter;
})();

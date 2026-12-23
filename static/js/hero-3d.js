(function () {
  "use strict";

  var canvas = document.getElementById("hero-3d-canvas");
  var hero = document.getElementById("hero");
  if (!canvas || !hero) return;

  // Respect prefers-reduced-motion
  if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    return;
  }

  // Feature-detect WebGL
  function canUseWebGL() {
    try {
      var test = document.createElement("canvas");
      return !!(
        window.WebGLRenderingContext &&
        (test.getContext("webgl2") || test.getContext("webgl") || test.getContext("experimental-webgl"))
      );
    } catch (_e) {
      return false;
    }
  }
  if (!canUseWebGL()) return;

  var isMobile = window.matchMedia("(max-width: 760px)").matches;
  var lowPower = (navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 4) ||
                 (navigator.deviceMemory && navigator.deviceMemory <= 4) ||
                 isMobile;

  var started = false;
  function lazyStart() {
    if (started) return;
    started = true;
    import("https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js")
      .then(function (THREE) {
        initScene(THREE);
      })
      .catch(function () {
        // Graceful fallback: CSS medallion and bronze orbital rings stay visible
      });
  }

  // Defer 3D boot until browser is idle after first paint
  if ("requestIdleCallback" in window) {
    window.requestIdleCallback(lazyStart, { timeout: 1400 });
  } else {
    window.setTimeout(lazyStart, 220);
  }

  function initScene(THREE) {
    var rect = hero.getBoundingClientRect();
    var width = Math.max(rect.width, 320);
    var height = Math.max(rect.height, 420);

    var renderer;
    try {
      renderer = new THREE.WebGLRenderer({
        canvas: canvas,
        alpha: true,
        antialias: !lowPower,
        powerPreference: "high-performance",
      });
    } catch (_e) {
      return;
    }

    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, lowPower ? 1.25 : 1.75));
    renderer.setSize(width, height, false);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.15;

    var scene = new THREE.Scene();
    var camera = new THREE.PerspectiveCamera(42, width / height, 0.1, 60);
    camera.position.set(0, 0, 9.5);

    // Warm luxury lighting
    var ambient = new THREE.AmbientLight(0xf6ead8, 0.55);
    scene.add(ambient);

    var keyLight = new THREE.DirectionalLight(0xf3d4ab, 2.2);
    keyLight.position.set(5, 5, 6);
    scene.add(keyLight);

    var rimLight = new THREE.PointLight(0xbc9165, 3.2, 22);
    rimLight.position.set(-4.5, -2.5, 4);
    scene.add(rimLight);

    var accentLight = new THREE.PointLight(0xfff1dc, 1.8, 16);
    accentLight.position.set(3, -1, 5);
    scene.add(accentLight);

    // Group positioned slightly toward the medallion side on desktop
    var worldGroup = new THREE.Group();
    scene.add(worldGroup);

    function positionGroup() {
      var isRTL = document.documentElement.dir === "rtl";
      if (window.innerWidth <= 760) {
        worldGroup.position.set(0, 1.35, -0.5);
        worldGroup.scale.setScalar(0.76);
      } else {
        worldGroup.position.set(isRTL ? -2.25 : 2.25, 0, 0);
        worldGroup.scale.setScalar(1.0);
      }
    }
    positionGroup();

    // Champagne-bronze metallic material
    var bronzeMat = new THREE.MeshStandardMaterial({
      color: 0xd0ab82,
      metalness: 0.88,
      roughness: 0.24,
      emissive: 0x2b1d11,
      emissiveIntensity: 0.22,
    });

    var bronzeThinMat = new THREE.MeshStandardMaterial({
      color: 0xe6caa5,
      metalness: 0.92,
      roughness: 0.18,
      transparent: true,
      opacity: 0.72,
    });

    // Interlocking sculptural rings
    var ring1 = new THREE.Mesh(
      new THREE.TorusGeometry(2.35, 0.028, 16, lowPower ? 72 : 120),
      bronzeMat
    );
    ring1.rotation.set(0.45, 0.2, 0.1);
    worldGroup.add(ring1);

    var ring2 = new THREE.Mesh(
      new THREE.TorusGeometry(2.85, 0.018, 16, lowPower ? 72 : 120),
      bronzeThinMat
    );
    ring2.rotation.set(-0.55, 0.35, -0.2);
    worldGroup.add(ring2);

    var ring3 = new THREE.Mesh(
      new THREE.TorusGeometry(3.35, 0.012, 12, lowPower ? 64 : 110),
      bronzeThinMat
    );
    ring3.rotation.set(1.05, -0.2, 0.4);
    worldGroup.add(ring3);

    // Floating faceted crystal/perfume-inspired prisms
    var crystalMat = new THREE.MeshPhysicalMaterial({
      color: 0xf4e3cc,
      metalness: 0.25,
      roughness: 0.1,
      transmission: 0.35,
      transparent: true,
      opacity: 0.78,
      clearcoat: 1.0,
      clearcoatRoughness: 0.08,
    });

    var crystals = [];
    var crystalCount = lowPower ? 5 : 9;
    var crystalGeo = new THREE.OctahedronGeometry(0.18, 0);
    for (var i = 0; i < crystalCount; i++) {
      var mesh = new THREE.Mesh(crystalGeo, i % 2 === 0 ? crystalMat : bronzeMat);
      var angle = (i / crystalCount) * Math.PI * 2;
      var radius = 2.6 + (i % 3) * 0.65;
      mesh.position.set(
        Math.cos(angle) * radius,
        Math.sin(angle * 1.5) * 1.9,
        (Math.random() - 0.5) * 2.2
      );
      var s = 0.55 + Math.random() * 0.9;
      mesh.scale.setScalar(s);
      mesh.userData = {
        baseY: mesh.position.y,
        speed: 0.4 + Math.random() * 0.55,
        phase: Math.random() * Math.PI * 2,
        rotSpeed: 0.004 + Math.random() * 0.008,
      };
      crystals.push(mesh);
      worldGroup.add(mesh);
    }

    // Golden dust splatter particles across the hero stage
    var particleCount = lowPower ? 140 : 340;
    var positions = new Float32Array(particleCount * 3);
    for (var p = 0; p < particleCount; p++) {
      positions[p * 3] = (Math.random() - 0.5) * 16;
      positions[p * 3 + 1] = (Math.random() - 0.5) * 9.5;
      positions[p * 3 + 2] = (Math.random() - 0.5) * 7;
    }
    var particleGeo = new THREE.BufferGeometry();
    particleGeo.setAttribute("position", new THREE.BufferAttribute(positions, 3));
    var particleMat = new THREE.PointsMaterial({
      color: 0xe4c69e,
      size: lowPower ? 0.045 : 0.055,
      transparent: true,
      opacity: 0.65,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    });
    var particles = new THREE.Points(particleGeo, particleMat);
    scene.add(particles);

    // Interactive mouse & touch pointer state
    var targetX = 0;
    var targetY = 0;
    var currentX = 0;
    var currentY = 0;

    function updatePointer(clientX, clientY) {
      var b = hero.getBoundingClientRect();
      targetX = ((clientX - b.left) / Math.max(b.width, 1) - 0.5) * 2;
      targetY = ((clientY - b.top) / Math.max(b.height, 1) - 0.5) * 2;
    }

    hero.addEventListener("pointermove", function (e) {
      updatePointer(e.clientX, e.clientY);
    }, { passive: true });

    hero.addEventListener("touchmove", function (e) {
      if (e.touches && e.touches[0]) {
        updatePointer(e.touches[0].clientX, e.touches[0].clientY);
      }
    }, { passive: true });

    // Resize handling
    function onResize() {
      var b = hero.getBoundingClientRect();
      var w = Math.max(b.width, 320);
      var h = Math.max(b.height, 420);
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h, false);
      positionGroup();
    }
    window.addEventListener("resize", onResize, { passive: true });

    // Pause loop when hero is off-screen or tab hidden
    var inView = true;
    var tabVisible = !document.hidden;
    if ("IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (entries) {
        inView = entries[0].isIntersecting;
      }, { threshold: 0.05 });
      io.observe(hero);
    }
    document.addEventListener("visibilitychange", function () {
      tabVisible = !document.hidden;
    });

    var clock = new THREE.Clock();
    function animate() {
      requestAnimationFrame(animate);
      if (!inView || !tabVisible) return;

      var t = clock.getElapsedTime();
      currentX += (targetX - currentX) * 0.05;
      currentY += (targetY - currentY) * 0.05;

      // Subtle interactive parallax rotation
      worldGroup.rotation.y = currentX * 0.28 + Math.sin(t * 0.22) * 0.08;
      worldGroup.rotation.x = currentY * 0.18 + Math.cos(t * 0.18) * 0.05;

      ring1.rotation.z = t * 0.14;
      ring2.rotation.x = -0.55 + t * 0.11;
      ring2.rotation.z = -0.2 - t * 0.08;
      ring3.rotation.y = -0.2 + t * 0.07;

      for (var j = 0; j < crystals.length; j++) {
        var c = crystals[j];
        c.position.y = c.userData.baseY + Math.sin(t * c.userData.speed + c.userData.phase) * 0.22;
        c.rotation.x += c.userData.rotSpeed;
        c.rotation.y += c.userData.rotSpeed * 1.3;
      }

      particles.rotation.y = t * 0.025 + currentX * 0.06;
      particles.rotation.x = currentY * 0.04;

      accentLight.position.x = 2.5 + currentX * 3.5;
      accentLight.position.y = -currentY * 2.5;

      renderer.render(scene, camera);
    }
    animate();
  }
})();

/**
 * scene.js – VocabVault 3D Background Scene
 * ===========================================
 * A cozy, pixelated-feeling floating word cloud using Three.js.
 * Words float gently in 3D space with soft pastel colours.
 *
 * Usage:
 *   <canvas id="vv-scene"></canvas>
 *   <script src="{% static 'js/scene.js' %}"></script>
 *   <script>VVScene.init('vv-scene');</script>
 *
 * The scene is purely decorative. It reads CSS variables so it
 * automatically adapts to dark/light mode.
 *
 * Dependencies: Three.js loaded via CDN in base.html
 */

window.VVScene = (function () {
  "use strict";

  // German vocabulary words that float around
  const WORDS = [
    "Hallo", "Lernen", "Wort", "Buch", "Sprache",
    "Schule", "Freund", "Reise", "Musik", "Nacht",
    "Tag", "Liebe", "Wasser", "Haus", "Zeit",
    "Kind", "Blume", "Sonne", "Stern", "Träum",
    "Erfolg", "Wissen", "Herz", "Licht", "Kraft",
  ];

  const COLORS_LIGHT = [0x70B8F5, 0xB8A9E8, 0x7ED8C7, 0xFFB84D, 0xFF9A56, 0xA8D0F7];
  const COLORS_DARK  = [0x70B8F5, 0xB8A9E8, 0x7ED8C7, 0xFFB84D, 0xA8D0F7, 0xE8E4F6];

  let renderer, scene, camera, particles = [], animId;

  /* ── Create a floating word sprite ───────────────────────────────────── */
  function makeWordSprite(text, color) {
    const canvas = document.createElement("canvas");
    canvas.width  = 256;
    canvas.height = 64;
    const ctx = canvas.getContext("2d");

    // Pixelated / cozy font feel
    ctx.font = "bold 28px 'Courier New', monospace";
    ctx.fillStyle = "#" + color.toString(16).padStart(6, "0");
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";

    // Soft glow
    ctx.shadowColor = "#" + color.toString(16).padStart(6, "0");
    ctx.shadowBlur  = 12;
    ctx.fillText(text, 128, 32);

    const texture  = new THREE.CanvasTexture(canvas);
    const material = new THREE.SpriteMaterial({ map: texture, transparent: true, opacity: 0.75 });
    const sprite   = new THREE.Sprite(material);
    sprite.scale.set(2.5, 0.65, 1);
    return sprite;
  }

  /* ── Public: initialise the scene ────────────────────────────────────── */
  function init(canvasId) {
    const canvas = document.getElementById(canvasId);
    if (!canvas || typeof THREE === "undefined") return;

    // Renderer
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(canvas.clientWidth, canvas.clientHeight);
    renderer.setClearColor(0x000000, 0); // transparent background

    // Scene & camera
    scene  = new THREE.Scene();
    camera = new THREE.PerspectiveCamera(60, canvas.clientWidth / canvas.clientHeight, 0.1, 100);
    camera.position.z = 10;

    // Soft ambient light (affects meshes, not sprites, but good practice)
    scene.add(new THREE.AmbientLight(0xffffff, 0.8));

    // Spawn word particles
    const isDark  = document.body.classList.contains("dark");
    const palette = isDark ? COLORS_DARK : COLORS_LIGHT;

    WORDS.forEach((word) => {
      const color  = palette[Math.floor(Math.random() * palette.length)];
      const sprite = makeWordSprite(word, color);

      // Random position in a sphere
      const theta = Math.random() * Math.PI * 2;
      const phi   = Math.acos(2 * Math.random() - 1);
      const r     = 4 + Math.random() * 4;
      sprite.position.set(
        r * Math.sin(phi) * Math.cos(theta),
        r * Math.sin(phi) * Math.sin(theta),
        r * Math.cos(phi) - 6,   // push a bit back
      );

      // Store individual drift data
      sprite.userData = {
        baseY:     sprite.position.y,
        speed:     0.3 + Math.random() * 0.5,
        phase:     Math.random() * Math.PI * 2,
        rotSpeed:  (Math.random() - 0.5) * 0.004,
        orbitR:    sprite.position.x,
        orbitAngle: theta,
        orbitSpeed: (Math.random() - 0.5) * 0.003,
      };

      scene.add(sprite);
      particles.push(sprite);
    });

    // Small floating cubes (pixelated feel)
    for (let i = 0; i < 18; i++) {
      const size = 0.06 + Math.random() * 0.12;
      const geo  = new THREE.BoxGeometry(size, size, size);
      const col  = palette[Math.floor(Math.random() * palette.length)];
      const mat  = new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0.4 });
      const cube = new THREE.Mesh(geo, mat);

      cube.position.set(
        (Math.random() - 0.5) * 14,
        (Math.random() - 0.5) * 10,
        (Math.random() - 0.5) * 6 - 5,
      );
      cube.userData = {
        rotX: (Math.random() - 0.5) * 0.02,
        rotY: (Math.random() - 0.5) * 0.02,
        baseY: cube.position.y,
        phase: Math.random() * Math.PI * 2,
        speed: 0.2 + Math.random() * 0.4,
      };
      scene.add(cube);
      particles.push(cube);
    }

    animate();
    window.addEventListener("resize", onResize);
  }

  /* ── Animation loop ───────────────────────────────────────────────────── */
  function animate() {
    animId = requestAnimationFrame(animate);
    const t = performance.now() * 0.001;

    particles.forEach((p) => {
      const d = p.userData;
      if (p.isSprite) {
        // Gentle orbit + bob
        d.orbitAngle += d.orbitSpeed;
        p.position.x  = Math.cos(d.orbitAngle) * d.orbitR;
        p.position.y  = d.baseY + Math.sin(t * d.speed + d.phase) * 0.5;
        p.material.opacity = 0.55 + 0.2 * Math.sin(t * d.speed * 0.7 + d.phase);
      } else {
        // Cubes: spin + float
        p.rotation.x += d.rotX;
        p.rotation.y += d.rotY;
        p.position.y  = d.baseY + Math.sin(t * d.speed + d.phase) * 0.3;
      }
    });

    // Gently rotate the whole scene
    scene.rotation.y = Math.sin(t * 0.05) * 0.12;

    renderer.render(scene, camera);
  }

  /* ── Handle resize ────────────────────────────────────────────────────── */
  function onResize() {
    if (!renderer) return;
    const canvas = renderer.domElement;
    const W = canvas.clientWidth;
    const H = canvas.clientHeight;
    renderer.setSize(W, H, false);
    camera.aspect = W / H;
    camera.updateProjectionMatrix();
  }

  /* ── Destroy (useful for SPA navigation) ─────────────────────────────── */
  function destroy() {
    cancelAnimationFrame(animId);
    window.removeEventListener("resize", onResize);
    particles = [];
    if (renderer) { renderer.dispose(); renderer = null; }
  }

  return { init, destroy };
})();

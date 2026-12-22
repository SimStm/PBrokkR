// three.js viewport: shows the generated maps on a MeshStandardMaterial.
// three.js expects OpenGL normal maps (green up) and flipY textures, which is how pbrgen writes them by default.
import * as THREE from "three";
import { OrbitControls } from "./vendor/three/OrbitControls.js";
import { RoomEnvironment } from "./vendor/three/RoomEnvironment.js";

// Mid grey (linear 0.5): a white-ish height with no albedo must not clip under the default light.
const NEUTRAL_ALBEDO = new THREE.Color(0.5, 0.5, 0.5);

export class Viewer {
  constructor(canvas) {
    this.canvas = canvas;
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 0.85;
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;

    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color(0x202328);
    const pmrem = new THREE.PMREMGenerator(this.renderer);
    this.scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

    this.camera = new THREE.PerspectiveCamera(35, 1, 0.01, 100);
    this.camera.position.set(0, 0, 4.2);
    this.controls = new OrbitControls(this.camera, canvas);
    this.controls.enableDamping = true;

    this.light = new THREE.DirectionalLight(0xffffff, 1.6);
    this.scene.add(this.light);
    this.azimuth = 135;
    this.elevation = 25;

    this.material = new THREE.MeshStandardMaterial({ color: NEUTRAL_ALBEDO, roughness: 1.0, metalness: 0.0 });
    this.mesh = new THREE.Mesh(new THREE.PlaneGeometry(2, 2, 1, 1), this.material);
    this.scene.add(this.mesh);

    this.textures = {};       // name -> THREE.Texture
    this.enabled = { albedo: true, normal: true, ao: true, roughness: true, displacement: true };
    this.tiling = 1;
    this.displacementScale = 0.06;
    this.normalScale = 1;
    this.flipGreen = false;
    this.loader = new THREE.TextureLoader();

    this.setMesh("plane");
    this.updateLight();
    this.installLightDrag();
    new ResizeObserver(() => this.resize()).observe(canvas.parentElement);
    this.resize();
    this.renderer.setAnimationLoop(() => {
      this.controls.update();
      this.renderer.render(this.scene, this.camera);
    });
  }

  setBackground(hex) { this.scene.background.set(hex); }

  resize() {
    const box = this.canvas.parentElement.getBoundingClientRect();
    this.renderer.setSize(box.width, box.height, false);
    this.camera.aspect = box.width / Math.max(box.height, 1);
    this.camera.updateProjectionMatrix();
  }

  setMesh(kind) {
    const geometries = {
      plane: () => new THREE.PlaneGeometry(2, 2, 512, 512),
      sphere: () => new THREE.SphereGeometry(1.1, 384, 192),
      cube: () => new THREE.BoxGeometry(1.5, 1.5, 1.5, 160, 160, 160),
      cylinder: () => new THREE.CylinderGeometry(0.9, 0.9, 1.8, 384, 192),
    };
    this.mesh.geometry.dispose();
    this.mesh.geometry = (geometries[kind] || geometries.plane)();
    // A slight tilt so the relief reads at a glance; orbit for any other view.
    this.mesh.rotation.set(kind === "plane" ? -0.45 : 0.35, kind === "plane" ? 0 : -0.5, 0);
  }

  // maps: {name: dataURL}. albedo, normal, ao, roughness, height are used.
  async setMaps(maps) {
    const wanted = { albedo: maps.albedo, normal: maps.normal, ao: maps.ao, roughness: maps.roughness,
                     height: maps.height };
    const loaded = await Promise.all(Object.entries(wanted).map(async ([name, url]) => {
      if (!url) return [name, null];
      const texture = await this.loader.loadAsync(url);
      texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
      texture.colorSpace = name === "albedo" ? THREE.SRGBColorSpace : THREE.NoColorSpace;
      texture.anisotropy = this.renderer.capabilities.getMaxAnisotropy();
      return [name, texture];
    }));
    for (const texture of Object.values(this.textures)) texture?.dispose();
    this.textures = Object.fromEntries(loaded);
    this.applyMaterial();
  }

  applyMaterial() {
    const t = this.textures;
    const m = this.material;
    const use = (name, flag) => (this.enabled[flag ?? name] && t[name]) || null;
    m.map = use("albedo");
    m.color.copy(m.map ? new THREE.Color(1, 1, 1) : NEUTRAL_ALBEDO);
    m.normalMap = use("normal");
    m.aoMap = use("ao");
    m.aoMapIntensity = 1.0;
    m.roughnessMap = use("roughness");
    m.roughness = 1.0;
    m.displacementMap = use("height", "displacement");
    m.displacementScale = this.displacementScale;
    m.displacementBias = -this.displacementScale * 0.5;
    m.normalScale.set(this.normalScale, this.flipGreen ? -this.normalScale : this.normalScale);
    for (const texture of Object.values(t)) {
      if (texture) texture.repeat.set(this.tiling, this.tiling);
    }
    m.needsUpdate = true;
  }

  setTiling(value) { this.tiling = value; this.applyMaterial(); }
  setDisplacement(value) { this.displacementScale = value; this.applyMaterial(); }
  setNormalScale(value) { this.normalScale = value; this.applyMaterial(); }
  setFlipGreen(value) { this.flipGreen = value; this.applyMaterial(); }
  setEnabled(name, value) { this.enabled[name] = value; this.applyMaterial(); }
  setWireframe(value) { this.material.wireframe = value; }
  setEnvironmentIntensity(value) { this.scene.environmentIntensity = value; }
  setLightIntensity(value) { this.light.intensity = value; }
  setExposure(value) { this.renderer.toneMappingExposure = value; }

  setLight(azimuth, elevation) {
    this.azimuth = azimuth;
    this.elevation = elevation;
    this.updateLight();
  }

  updateLight() {
    const az = THREE.MathUtils.degToRad(this.azimuth);
    const el = THREE.MathUtils.degToRad(this.elevation);
    // Azimuth 0 = light from the right (+x), 90 = from the top (+y); elevation measured from the surface plane.
    this.light.position.set(Math.cos(el) * Math.cos(az), Math.cos(el) * Math.sin(az), Math.sin(el)).multiplyScalar(5);
    this.onLightChange?.(this.azimuth, this.elevation);
  }

  installLightDrag() {
    let dragging = false;
    this.canvas.addEventListener("pointerdown", (event) => {
      if (!event.shiftKey) return;
      dragging = true;
      this.controls.enabled = false;
      this.canvas.setPointerCapture(event.pointerId);
    });
    this.canvas.addEventListener("pointermove", (event) => {
      if (!dragging) return;
      const azimuth = (this.azimuth - event.movementX * 0.5 + 360) % 360;
      const elevation = THREE.MathUtils.clamp(this.elevation - event.movementY * 0.3, 2, 90);
      this.setLight(azimuth, elevation);
    });
    const stop = (event) => {
      if (!dragging) return;
      dragging = false;
      this.controls.enabled = true;
      this.canvas.releasePointerCapture(event.pointerId);
    };
    this.canvas.addEventListener("pointerup", stop);
    this.canvas.addEventListener("pointercancel", stop);
  }
}

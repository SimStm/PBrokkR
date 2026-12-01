// Simple-mode macros: a line-for-line mirror of pbrgen/macros.py (see the notes there).
// Only + - * / and Math.floor, so the results are bit-identical with Python; tests/test_macros.py and
// scripts/ui_smoke.py check both against tests/fixtures/macro_cases.json.

// UI metadata. `params` lists what the macro can move ("Ver no avançado"); `kinds` limits it to some inputs.
export const MACROS = [
  { name: "relief_depth", type: "float", min: 0, max: 3, step: 0.05, neutral: 1,
    params: ["normal_strength", "ao_strength", "cavity_strength", "curvature_strength"],
    affects: ["normal", "ao", "cavity", "curvature"] },
  { name: "detail_scale", type: "float", min: -1, max: 1, step: 0.05, neutral: 0,
    params: ["ao_radii", "curvature_radii", "cavity_radius", "photo_weight_micro", "photo_weight_fine",
             "photo_weight_large"],
    affects: ["height", "ao", "curvature", "cavity"] },
  { name: "smooth", type: "float", min: 0, max: 1, step: 0.05, neutral: 0,
    params: ["height_blur", "photo_weight_micro"], affects: ["height", "normal", "ao"] },
  { name: "ao_amount", type: "float", min: 0, max: 2, step: 0.05, neutral: 1,
    params: ["ao_strength", "cavity_strength"], affects: ["ao", "cavity", "packed"] },
  { name: "roughness", type: "float", min: -1, max: 1, step: 0.05, neutral: 0,
    params: ["roughness_min", "roughness_max"], affects: ["roughness", "smoothness", "packed"] },
  { name: "crevices", type: "float", min: 0, max: 2, step: 0.05, neutral: 0, kinds: ["photo"],
    params: ["photo_crevice_strength", "cavity_strength"], affects: ["height", "normal", "cavity"] },
  { name: "seamless", type: "bool", neutral: null, kinds: ["photo", "height", "normal"], params: ["seam_mode"], affects: ["height", "albedo"] },
  { name: "invert", type: "bool", neutral: false, params: ["height_invert"], affects: ["height", "normal", "ao"] },
];

export const r4 = (x) => Math.floor(x * 10000 + 0.5) / 10000;
const clamp01 = (x) => (x < 0 ? 0 : x > 1 ? 1 : x);

const APPLY = {
  relief_depth(p, v) {
    const k = (1 + v) / 2;
    p.normal_strength = r4(p.normal_strength * v);
    p.ao_strength = r4(p.ao_strength * k);
    p.cavity_strength = r4(p.cavity_strength * k);
    p.curvature_strength = r4(p.curvature_strength * k);
  },
  detail_scale(p, v) {
    const f = 1 + 0.5 * v;
    p.ao_radii = p.ao_radii.map((r) => r4(r * f));
    p.curvature_radii = p.curvature_radii.map((r) => r4(r * f));
    p.cavity_radius = r4(p.cavity_radius * f);
    if (p.input_kind === "photo") {
      p.photo_weight_micro = r4(p.photo_weight_micro * (1 - v));
      p.photo_weight_fine = r4(p.photo_weight_fine * (1 - 0.5 * v));
      p.photo_weight_large = r4(p.photo_weight_large * (1 + v));
    }
  },
  smooth(p, v) {
    p.height_blur = r4(p.height_blur + 3 * v);
    if (p.input_kind === "photo") p.photo_weight_micro = r4(p.photo_weight_micro * (1 - v));
  },
  ao_amount(p, v) {
    p.ao_strength = r4(p.ao_strength * v);
    p.cavity_strength = r4(p.cavity_strength * v);
  },
  roughness(p, v) {
    p.roughness_min = r4(clamp01(p.roughness_min + 0.4 * v));
    p.roughness_max = r4(clamp01(p.roughness_max + 0.4 * v));
  },
  crevices(p, v) {
    if (p.input_kind !== "photo") return;
    p.photo_crevice_strength = r4(p.photo_crevice_strength + v);
    p.cavity_strength = r4(p.cavity_strength * (1 + 0.5 * v));
  },
  seamless(p, on) {
    // On: the mode that passed the seam tests for the kind (periodic: no duplicated content).
    if (!on) p.seam_mode = "none";
    else if (p.seam_mode === "none") {
      if (p.input_kind === "photo") p.seam_mode = "periodic";
      else if (p.input_kind === "height") p.seam_mode = "periodic_blend";
      else p.seam_mode = "offset_blend";
    }
  },
  invert(p, on) {
    if (on) p.height_invert = !p.height_invert;
  },
};

// Returns a copy of the full parameter object with the macros ({name: value}) applied in MACROS order.
// A missing name, null or undefined leaves its parameters alone.
export function applyMacros(params, macros = {}) {
  const p = structuredClone(params);
  for (const name of Object.keys(macros)) {
    if (!(name in APPLY)) throw new Error(`unknown macro '${name}'`);
  }
  for (const [name, apply] of Object.entries(APPLY)) {
    const value = macros[name];
    if (value !== null && value !== undefined) apply(p, value);
  }
  return p;
}

// Preset/defaults, then explicit overrides, then macros, then the overrides again: an explicit value always wins
// and the macros see the final input kind. Same order as `pbrgen generate -p PRESET --set ... --macro ...`.
export function effectiveParams(base, overrides, macros) {
  return { ...applyMacros({ ...base, ...overrides }, macros), ...structuredClone(overrides) };
}

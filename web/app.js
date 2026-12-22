// PBrokkR web UI (package and CLI: pbrgen). The desktop shell (dock, menus, dialogs, library) is web/workspace.js.
// State: a base (defaults + the loaded preset), explicit overrides (advanced controls, export step,
// input kind) and simple-mode macros. The parameters sent to /api/run are effectiveParams(base, overrides, macros),
// the same order as `pbrokkr-cli generate -p PRESET --set ... --macro ...`.
import { Viewer } from "./viewer.js";
import { AdvancedPanel } from "./advanced.js";
import { MACROS, applyMacros, effectiveParams } from "./macros.js";
import { applyI18n, language, setLanguage, t } from "./i18n.js";
import { api, postJson } from "./api.js";
import { initWorkspace } from "./workspace.js";
import { applyIcons, icon } from "./icons.js";
import { applyLook, onLook } from "./look.js";
import { toast } from "./toast.js";

const $ = (id) => document.getElementById(id);
const RUN_DEBOUNCE_MS = 150;
const DRAFT_DELAY_MS = 4000;  // how long after the last edit the automatic draft is sent
const VIEW_BACKGROUND = { dark: 0x202328, light: 0xdfe3e9 };
const THUMB_ORDER = ["albedo", "height", "normal", "ao", "curvature", "cavity", "roughness", "smoothness", "mask",
                     "tone", "slope", "slope_height", "packed"];
// Procedural card: the sliders shown for each generator (labels proc.<key> in i18n, help from /api/params).
const PROC_SLIDERS = {
  bubbles: ["proc_bubble_min_radius", "proc_bubble_max_radius", "proc_bubble_coverage", "proc_bubble_overlap"],
  ropes: ["proc_rope_direction", "proc_rope_jitter", "proc_rope_wavelength", "proc_rope_length", "proc_rope_sharpness"],
  billows: ["proc_billow_scale", "proc_billow_octaves", "proc_billow_persistence", "proc_billow_lacunarity",
            "proc_billow_softness"],
};
// Export step: which *_enabled parameter writes which map.
const EXPORT_MAPS = [["normal_enabled", "normal"], ["ao_enabled", "ao"], ["roughness_enabled", "roughness"],
                     ["pack_enabled", "packed"], ["curvature_enabled", "curvature"], ["cavity_enabled", "cavity"],
                     ["smoothness_enabled", "smoothness"], ["mask_enabled", "mask"], ["tone_enabled", "tone"],
                     ["slope_enabled", "slope"], ["slope_pack_height", "slope_height"], ["albedo_enabled", "albedo"]];

const sameValue = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const clone = (value) => structuredClone(value);

const state = {
  schema: {},
  profiles: {},       // /api/profiles: export profiles with pt/en labels and summaries
  defaults: {},
  base: {},           // defaults + preset
  presetName: "default",
  overrides: {},
  macros: {},
  params: {},         // effective
  macroMoved: new Set(),
  kindChosen: false,  // the user (or a preset) picked the input kind: do not auto-detect it
  upload: null,
  mode: "simple",
  macroFilter: null,  // macro name whose parameters the advanced panel shows
  selectedMap: "height",
  thumbSource: "pipeline",  // "profile": the thumbnails show the active export profile's files
  selectedFile: null,
  lastResult: null,
  lastExport: null,
  runSequence: 0,
  settings: null,     // /api/settings: the library folder, the version
  material: null,     // the saved material being edited: { path, name, category, example }
  exportDir: null,    // a folder chosen for the export; null = <library>/exports/<prefix>
  exportFresh: false, // the export folder already holds exactly this export: nothing to redo
  exporting: false,
  savedKey: null,     // snapshotKey() of what is on disk (or of the untouched start)
  dirty: false,       // there is work that no material file holds
  draftExists: false, // the server holds an automatic draft
};

const viewer = new Viewer($("viewport"));
let advanced = null;
let workspace = null;

function storageGet(key) { try { return localStorage.getItem(key); } catch { return null; } }
function storageSet(key, value) { try { localStorage.setItem(key, value); } catch { /* private window */ } }

// ------------------------------------------------------------------------------------------------------------
// Messages

// The current error stays as a card among the notices (web/toast.js) until it is gone; a click dismisses it.
function showError(message) {
  $("error").hidden = !message;
  $("error").textContent = message || "";
}

// The status bar's line: the last thing the app did (saved, exported, opened).
function setStatus(message) {
  $("status-text").textContent = message || "";
  $("status-text").title = message || "";
}

// ------------------------------------------------------------------------------------------------------------
// Unsaved work and its automatic draft: DRAFT_DELAY_MS after an edit the whole document goes to the server
// (POST /api/draft, one file in <library>/.cache). Saving a material clears it; the welcome window, the File menu and
// a notice after a reload bring it back, with the image that was open.

const snapshotKey = () => JSON.stringify([state.params, state.upload ? state.upload.id : null]);
let draftTimer = null;
let draftKey = null;      // the snapshot the server already has
let draftFailed = false;  // said once per run, not at every edit

function refreshDirty() {
  const key = snapshotKey();
  state.dirty = canRun() && key !== state.savedKey;
  $("unsaved").hidden = !state.dirty;
  clearTimeout(draftTimer);
  if (state.dirty && key !== draftKey) draftTimer = setTimeout(flushDraft, DRAFT_DELAY_MS);
}

const draftBody = () => ({
  name: state.material?.name || currentStem(), project: state.material?.path || null,
  document: { preset: state.presetName, base: state.base, overrides: state.overrides, macros: state.macros,
              material: state.material, upload_id: state.upload ? state.upload.id : null },
});

async function flushDraft() {
  clearTimeout(draftTimer);
  const key = snapshotKey();
  if (!state.dirty || key === draftKey) return;
  try {
    await postJson("/api/draft", draftBody());
    draftKey = key;
    state.draftExists = true;
  } catch (error) {
    if (!draftFailed) toast(t("draft.failed"), "warn", { detail: error.message });
    draftFailed = true;
  }
}

// `key`: the snapshot that was written (the user may have edited more while the file was being saved).
function markSaved(key = snapshotKey(), clearDraft = false) {
  state.savedKey = key;
  if (clearDraft) {
    draftKey = null;
    state.draftExists = false;
    postJson("/api/draft", { clear: true }).catch(() => {});
  }
  refreshDirty();
}

async function recoverDraft() {
  const draft = await api("/api/draft?doc=1");
  state.draftExists = draft.exists;
  if (!draft.exists) { toast(t("draft.none")); return; }
  const doc = draft.document;
  const known = (values) => Object.fromEntries(Object.entries(values || {}).filter(([key]) => key in state.defaults));
  let image = null;
  if (doc.upload_id) image = await api(`/api/uploads/${encodeURIComponent(doc.upload_id)}`).catch(() => null);
  state.base = { ...clone(state.defaults), ...known(doc.base) };
  state.presetName = doc.preset || "default";
  state.overrides = known(doc.overrides);
  state.macros = Object.fromEntries(Object.entries(doc.macros || {}).filter(([name]) => MACROS.some((m) => m.name === name)));
  state.material = doc.material || null;
  state.kindChosen = true;
  state.savedKey = null;
  if (image) setUpload(image);
  else clearUpload();
  draftKey = snapshotKey();
  refreshDirty();
  showError("");
  if (doc.upload_id && !image) toast(t("draft.noImage"), "warn", { title: t("draft.recovered") });
  else toast(draft.name || currentStem(), "ok", { title: t("draft.recovered") });
}

// ------------------------------------------------------------------------------------------------------------
// State changes

let lastKind = null;

function recompute() {
  state.params = effectiveParams(state.base, state.overrides, state.macros);
  const withoutMacros = effectiveParams(state.base, state.overrides, {});
  state.macroMoved = new Set(Object.keys(state.params).filter((k) => !sameValue(state.params[k], withoutMacros[k])));
  if (state.params.input_kind !== lastKind) {
    lastKind = state.params.input_kind;
    advanced.setKind(lastKind);
    buildMacros();
    buildExportMaps();
  }
  advanced.refresh(state.params, state.macroMoved);
  refreshMacros(withoutMacros);
  refreshInputStep();
  refreshProcedural();
  refreshPhysical();
  refreshExportStep();
  refreshFields();
  markExportStale();
  viewer.setFlipGreen(state.params.normal_convention === "directx");
  $("convention-note").hidden = state.params.normal_convention !== "directx";
  updateCli();
  refreshDirty();
  scheduleRun();
}

function setOverride(key, value) {
  state.overrides[key] = value;
  if (key === "input_kind") state.kindChosen = true;
  recompute();
}

// Back to the default: drop the override if base + macros already give the default, else pin it.
function resetKey(key, update = true) {
  delete state.overrides[key];
  if (!sameValue(effectiveParams(state.base, state.overrides, state.macros)[key], state.defaults[key])) {
    state.overrides[key] = clone(state.defaults[key]);
  }
  if (update) recompute();
}

function resetAll() {
  const kind = state.params.input_kind;
  state.base = clone(state.defaults);
  state.presetName = "default";
  state.overrides = { input_kind: kind };
  state.macros = {};
  if ([...$("preset-list").options].some((o) => o.value === "default")) $("preset-list").value = "default";
  recompute();
}

function loadPreset(name, params) {
  state.base = { ...clone(state.defaults), ...clone(params) };
  state.presetName = name;
  state.overrides = {};
  state.macros = {};
  if ("input_kind" in params) state.kindChosen = true;
  else if (state.params.input_kind) state.overrides.input_kind = state.params.input_kind;
  recompute();
}

// A new material without an image: the height comes from the procedural generator.
function startProcedural() {
  state.material = null;
  state.base = clone(state.defaults);
  state.presetName = "default";
  state.overrides = { input_kind: "procedural" };
  state.macros = {};
  state.kindChosen = true;
  clearUpload();
}

// ------------------------------------------------------------------------------------------------------------
// Step 1: input

function refreshInputStep() {
  for (const card of document.querySelectorAll("#kind-cards .card")) {
    const active = card.dataset.kind === state.params.input_kind;
    card.classList.toggle("active", active);
    card.setAttribute("aria-checked", String(active));
    card.classList.toggle("guessed", Boolean(state.upload) && card.dataset.kind === state.upload.guess_kind);
  }
}

function renderFileInfo() {
  const info = state.upload;
  const box = $("file-info");
  const material = state.material ? state.material.name : "";
  document.title = material ? `${material} · PBrokkR` : "PBrokkR";
  box.innerHTML = "";
  if (material) {
    const tag = document.createElement("b");
    tag.className = "material-name";
    tag.textContent = material;
    box.append(tag, " · ");
  }
  if (!info) { box.append(t(procedural() ? "kind.procedural" : "top.noFile")); box.title = state.material?.path || ""; return; }
  const name = document.createElement("b");
  name.textContent = info.name;
  box.append(name, ` · ${info.width}×${info.height} · ${info.channels} ch`);
  box.title = state.material?.path || info.path;
}

async function uploadFile(file) {
  if (!file) return;
  $("file-info").textContent = t("input.uploading", { name: file.name });
  try {
    setUpload(await api("/api/upload", { method: "POST", headers: { "X-Filename": file.name }, body: file }));
    workspace.setArea("material");
  } catch (error) {
    $("file-info").textContent = t("input.failed");
    showError(error.message);
  }
}

function setUpload(info) {
  state.upload = info;
  renderFileInfo();
  $("drop").classList.add("compact");  // the input is chosen: keep the drop zone as a one-line "replace"
  $("drop").querySelector("strong").dataset.i18n = "input.replace";
  applyI18n($("drop"));
  updateExportButtons();
  const url = new URL(window.location.href);
  url.searchParams.set("upload", info.id);  // a reload keeps the input
  window.history.replaceState(null, "", url);
  if (!state.kindChosen && info.guess_kind) state.overrides.input_kind = info.guess_kind;
  recompute();
}

function clearUpload() {
  state.upload = null;
  $("drop").classList.remove("compact");
  $("drop").querySelector("strong").dataset.i18n = "input.drop";
  applyI18n($("drop"));
  const url = new URL(window.location.href);
  url.searchParams.delete("upload");
  window.history.replaceState(null, "", url);
  recompute();
  renderFileInfo();
}

async function refreshPresets(select) {
  const { presets } = await api("/api/presets");
  $("preset-list").replaceChildren(...presets.map((name) => new Option(name, name)));
  if (select && presets.includes(select)) $("preset-list").value = select;
}

// A run is possible with an upload, or without one for a procedural height.
const canRun = () => Boolean(state.upload) || state.params.input_kind === "procedural";
const procedural = () => state.params.input_kind === "procedural";

function currentStem() {
  if (procedural()) return state.params.proc_layers.trim() ? "proc_mix" : `proc_${state.params.proc_generator}`;
  return state.upload ? state.upload.stem : "Texture";
}

let procBuiltFor = null;

function buildProcSliders() {
  const generator = state.params.proc_generator;
  procBuiltFor = `${generator}|${language()}`;
  const box = $("proc-sliders");
  box.replaceChildren();
  for (const key of PROC_SLIDERS[generator] || []) {
    const info = state.schema[key];
    if (!info) continue;
    const row = document.createElement("div");
    row.className = "proc-slider";
    row.dataset.key = key;
    row.title = language() === "pt" ? info.help_pt : info.help_en;
    const head = document.createElement("div");
    head.className = "head";
    const label = document.createElement("span");
    label.textContent = t(`proc.${key}`);
    const value = document.createElement("output");
    head.append(label, value);
    const input = document.createElement("input");
    input.type = "range";
    const [min, max, step] = info.range || [0, 1, 0.01];
    Object.assign(input, { min, max, step });
    input.addEventListener("input", () => setOverride(key, Number(input.value)));
    input.addEventListener("dblclick", () => resetKey(key));
    row.append(head, input);
    box.append(row);
  }
}

function refreshProcedural() {
  const on = procedural();
  $("proc-panel").hidden = !on;
  $("drop").hidden = on;
  updateExportButtons();
  if (!on) return;
  const p = state.params;
  if (procBuiltFor !== `${p.proc_generator}|${language()}`) buildProcSliders();
  $("proc-generator").value = p.proc_generator;
  if (document.activeElement !== $("proc-seed")) $("proc-seed").value = String(p.proc_seed);
  if (document.activeElement !== $("proc-layers")) $("proc-layers").value = p.proc_layers;
  for (const row of $("proc-sliders").children) {
    const key = row.dataset.key;
    row.querySelector("input").value = p[key];
    row.querySelector("output").textContent = Number(p[key]).toFixed(Number.isInteger(p[key]) ? 0 : 2);
  }
}

// ------------------------------------------------------------------------------------------------------------
// Step 2: simple mode (macros)

const macroRows = {};

function visibleMacros() {
  return MACROS.filter((m) => !m.kinds || m.kinds.includes(state.params.input_kind));
}

function chipsFor(maps) {
  const chips = document.createElement("span");
  chips.className = "chips";
  const label = document.createElement("span");
  label.className = "chips-label";
  label.textContent = `${t("simple.affects")}:`;
  chips.append(label);
  for (const map of maps) {
    const chip = document.createElement("span");
    chip.className = "chip";
    chip.textContent = t(`map.${map}`);
    chips.append(chip);
  }
  return chips;
}

function buildMacros() {
  const container = $("macros");
  container.replaceChildren();
  for (const key of Object.keys(macroRows)) delete macroRows[key];
  for (const macro of visibleMacros()) {
    const row = document.createElement("div");
    row.className = "macro";
    row.dataset.macro = macro.name;
    const head = document.createElement("div");
    head.className = "macro-head";
    const label = document.createElement("b");
    label.textContent = t(`macro.${macro.name}`);
    head.append(label);
    row.append(head);
    let input;
    let output = null;
    if (macro.type === "bool") {
      const toggle = document.createElement("label");
      toggle.className = "switch";
      input = document.createElement("input");
      input.type = "checkbox";
      const text = document.createElement("span");
      toggle.append(input, text);
      head.append(toggle);
      input.addEventListener("change", () => setMacro(macro, input.checked));
      output = text;
    } else {
      output = document.createElement("output");
      head.append(output);
      input = document.createElement("input");
      input.type = "range";
      Object.assign(input, { min: macro.min, max: macro.max, step: macro.step });
      input.addEventListener("input", () => setMacro(macro, Number(input.value)));
      input.addEventListener("dblclick", () => setMacro(macro, macro.neutral));
      const ends = document.createElement("div");
      ends.className = "ends";
      ends.innerHTML = `<span></span><span></span>`;
      ends.children[0].textContent = t(`macro.${macro.name}.lo`);
      ends.children[1].textContent = t(`macro.${macro.name}.hi`);
      row.append(input, ends);
    }
    const desc = document.createElement("div");
    desc.className = "desc";
    desc.textContent = t(`macro.${macro.name}.desc`);
    const foot = document.createElement("div");
    foot.className = "foot";
    const see = document.createElement("button");
    see.type = "button";
    see.className = "link";
    see.textContent = t("simple.seeAdvanced");
    see.addEventListener("click", () => showMacroInAdvanced(macro));
    foot.append(chipsFor(macro.affects), see);
    row.append(desc, foot);
    container.append(row);
    macroRows[macro.name] = { row, input, output, macro };
  }
}

// The value shown for a macro: its own if set, else neutral (seamless: what the preset already does).
function macroValue(macro, withoutMacros) {
  const value = state.macros[macro.name];
  if (value !== undefined && value !== null) return value;
  if (macro.name === "seamless") return withoutMacros.seam_mode !== "none";
  return macro.neutral;
}

function refreshMacros(withoutMacros) {
  for (const { row, input, output, macro } of Object.values(macroRows)) {
    const value = macroValue(macro, withoutMacros);
    if (macro.type === "bool") {
      input.checked = Boolean(value);
      output.textContent = value ? t("simple.on") : t("simple.off");
    } else {
      input.value = value;
      output.textContent = Number(value).toFixed(2);
    }
    row.classList.toggle("moved", state.macros[macro.name] !== undefined);
  }
}

function setMacro(macro, value) {
  const withoutMacros = effectiveParams(state.base, state.overrides, {});
  const neutral = macro.name === "seamless" ? withoutMacros.seam_mode !== "none" : macro.neutral;
  if (value === neutral) delete state.macros[macro.name];
  else state.macros[macro.name] = value;
  recompute();
}

function showMacroInAdvanced(macro) {
  state.macroFilter = macro.name;
  setMode("advanced");
  $("param-search").value = "";
  applyFilter();
  advanced.flash(macro.params);
}

// Physical scale (tile_size_m, height_range_m): plain parameters shown in simple mode. When both are set the normal
// strength is derived (Params.effective_normal_strength), so the note shows it.
function refreshPhysical() {
  const p = state.params;
  for (const [id, key] of [["physical-tile", "tile_size_m"], ["physical-height", "height_range_m"]]) {
    if (document.activeElement !== $(id)) $(id).value = p[key] ? String(p[key]) : "";
  }
  const on = p.tile_size_m > 0 && p.height_range_m > 0;
  const width = p.reference_size || (state.upload ? state.upload.width : 1024);
  const strength = on ? (p.height_range_m / p.tile_size_m) * width : p.normal_strength;
  $("physical-note").textContent = on ? t("physical.on", { s: strength.toFixed(2) }) : t("physical.off");
}

// ------------------------------------------------------------------------------------------------------------
// Step 2: advanced mode

function applyFilter() {
  const macro = MACROS.find((m) => m.name === state.macroFilter);
  $("macro-filter").hidden = !macro;
  if (macro) $("macro-filter-text").textContent = t("adv.filtered", { name: t(`macro.${macro.name}`) });
  const count = advanced.filter($("param-search").value, macro ? new Set(macro.params) : null);
  $("no-match").hidden = count > 0;
}

function setMode(mode) {
  state.mode = mode === "advanced" ? "advanced" : "simple";
  storageSet("pbrgen.mode", state.mode);
  $("simple-panel").hidden = state.mode !== "simple";
  $("advanced-panel").hidden = state.mode !== "advanced";
  for (const button of document.querySelectorAll("#mode-switch button")) {
    button.classList.toggle("active", button.dataset.mode === state.mode);
  }
  if (state.mode === "simple") state.macroFilter = null;
  updateUrl({ mode: state.mode });
}

// ------------------------------------------------------------------------------------------------------------
// Step 3: export

function buildExportMaps() {
  const container = $("export-maps");
  container.replaceChildren();
  for (const [key, map] of EXPORT_MAPS) {
    if (map === "albedo" && state.params.input_kind !== "photo") continue;
    const label = document.createElement("label");
    const box = document.createElement("input");
    box.type = "checkbox";
    box.dataset.key = key;
    box.addEventListener("change", () => setOverride(key, box.checked));
    const text = document.createElement("span");
    text.textContent = t(`map.${map}`);
    label.append(box, text);
    container.append(label);
  }
}

// Export profiles (pbrgen/profiles.py): the select, its one-line summary, and the files the export will write.
function buildProfiles() {
  const select = $("export-profile");
  const lang = language();
  select.replaceChildren(...Object.entries(state.profiles).map(([key, info]) =>
    new Option(lang === "pt" ? info.label_pt : info.label_en, key)));
  if (state.params.export_profile) select.value = state.params.export_profile;
}

function renderPlannedFiles() {
  const files = state.lastResult ? state.lastResult.files : null;
  const list = $("export-files");
  list.replaceChildren();
  if (!files) {
    const item = document.createElement("li");
    item.textContent = t("export.filesPending");
    list.append(item);
    return;
  }
  for (const name of files) {
    const item = document.createElement("li");
    item.textContent = name;
    list.append(item);
  }
}

function refreshExportStep() {
  const p = state.params;
  const profile = state.profiles[p.export_profile];
  const engine = p.export_profile !== "standalone";
  $("export-profile").value = p.export_profile;
  $("export-profile-desc").textContent = profile ? (language() === "pt" ? profile.summary_pt : profile.summary_en) : "";
  $("export-by-profile").hidden = !engine;
  $("export-convention").value = engine && profile.normal_convention ? profile.normal_convention : p.normal_convention;
  for (const id of ["export-convention", "export-bits"]) $(id).disabled = engine;
  for (const box of $("export-maps").querySelectorAll("input")) {
    box.checked = Boolean(p[box.dataset.key]);
    box.disabled = engine;
  }
  const size = $("export-size");
  if (![...size.options].some((o) => Number(o.value) === p.resize)) size.add(new Option(`${p.resize} px`, p.resize));
  size.value = String(p.resize);
  $("export-bits").value = String(p.height_bits);
  $("export-height-format").value = p.height_format;
  $("export-height-format").disabled = engine;
  const stem = currentStem();
  if (document.activeElement !== $("export-prefix")) {
    $("export-prefix").value = p.output_prefix === "Texture" ? stem : p.output_prefix;
  }
  const prefix = p.output_prefix === "Texture" ? stem : p.output_prefix;
  $("export-dir").textContent = state.exportDir || (state.settings ? `${state.settings.exports}/${prefix}` : "");
  $("export-dir-reset").hidden = !state.exportDir;
}

// ------------------------------------------------------------------------------------------------------------
// Labelled fields built from /api/params: one control per parameter with its own label (i18n "field.<key>") and a
// "?" that opens the help of the single source (pbrgen/params.py + param_help.py), in the UI language.

const fields = {};  // key -> { set }
const FIELD_GROUPS = { "texpack-main": ["texpack_enabled", "texpack_kind"],
                       "texpack-extra": ["texpack_name", "texpack_alpha_mode", "texpack_alpha_cutoff", "texpack_double_sided",
                                         "texpack_atlas", "texpack_translucency"] };

function helpToggle(key, after) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = "help-btn";
  button.textContent = "?";
  button.title = t("adv.help");
  button.addEventListener("click", (event) => {
    event.preventDefault();
    const open = after.nextElementSibling?.classList.contains("help") ? after.nextElementSibling : null;
    if (open) { open.remove(); button.classList.remove("open"); return; }
    after.after(advanced.makeHelp(key, state.schema[key]));
    button.classList.add("open");
  });
  return button;
}

function buildField(key) {
  const info = state.schema[key];
  const row = document.createElement("label");
  row.className = "row field-row";
  row.dataset.key = key;
  const label = document.createElement("span");
  label.className = "label";
  label.textContent = t(`field.${key}`);
  let input;
  let set;
  if (info.choices) {
    input = document.createElement("select");
    for (const choice of info.choices) {
      const text = t(`choice.${key}.${choice}`);
      input.add(new Option(text.startsWith("choice.") ? String(choice) : text, String(choice)));
    }
    input.addEventListener("change", () => setOverride(key, input.value));
    set = (value) => { input.value = String(value); };
  } else if (info.type === "bool") {
    input = document.createElement("input");
    input.type = "checkbox";
    input.addEventListener("change", () => setOverride(key, input.checked));
    set = (value) => { input.checked = Boolean(value); };
    row.classList.add("check");
  } else if (info.type === "float" || info.type === "int") {
    input = document.createElement("input");
    input.type = "number";
    const [min, max, step] = info.range || [0, 1, 0.01];
    Object.assign(input, { min, max, step });
    input.addEventListener("change", () => { if (input.value !== "") setOverride(key, Number(input.value)); });
    set = (value) => { if (document.activeElement !== input) input.value = String(value); };
  } else {
    input = document.createElement("input");
    input.type = "text";
    input.spellcheck = false;
    if (key === "texpack_name") input.placeholder = t("field.texpack_name.placeholder");
    input.addEventListener("change", () => setOverride(key, input.value.trim()));
    set = (value) => { if (document.activeElement !== input) input.value = value ?? ""; };
  }
  input.id = `field-${key}`;
  row.append(label, input, helpToggle(key, row));
  fields[key] = { set, row };
  return row;
}

function buildFields() {
  for (const [id, keys] of Object.entries(FIELD_GROUPS)) $(id).replaceChildren(...keys.map(buildField));
  // The export step's own rows get the same "?" from the same source.
  for (const row of document.querySelectorAll("#step-export [data-help-key]")) {
    row.querySelector(".help-btn")?.remove();
    if (row.nextElementSibling?.classList.contains("help")) row.nextElementSibling.remove();
    row.append(helpToggle(row.dataset.helpKey, row));
  }
}

function refreshFields() {
  for (const [key, field] of Object.entries(fields)) field.set(state.params[key]);
  const on = Boolean(state.params.texpack_enabled);
  for (const key of Object.keys(fields)) if (key !== "texpack_enabled") fields[key].row.classList.toggle("off", !on);
  $("texpack-more").hidden = !on;
}

// ------------------------------------------------------------------------------------------------------------
// Export: the folder, and "nothing changed since the last export" (the slow step is not redone for nothing).

function exportBody() {
  return { upload_id: state.upload && !procedural() ? state.upload.id : null, params: state.params,
           out_dir: state.exportDir || undefined };
}

function updateExportButtons() {
  const off = !canRun() || state.exporting || state.exportFresh;
  for (const id of ["export", "export-go"]) {
    $(id).disabled = off;
    $(id).title = state.exportFresh ? t("export.fresh") : "";
  }
  $("export").querySelector("span").textContent = state.exportFresh ? t("top.exported") : t("top.export");
  $("export-fresh").hidden = !state.exportFresh;
}

let freshTimer = null;
let freshSequence = 0;
// Any change may make the export stale: enable the button at once, then ask the server what is on disk.
function markExportStale() {
  state.exportFresh = false;
  updateExportButtons();
  clearTimeout(freshTimer);
  if (canRun()) freshTimer = setTimeout(checkExportFresh, 250);
}

async function checkExportFresh() {
  const sequence = ++freshSequence;
  try {
    const { fresh } = await postJson("/api/export/status", exportBody());
    if (sequence === freshSequence) state.exportFresh = fresh;
  } catch { /* invalid parameters: the run shows the error */ }
  updateExportButtons();
}

function setExportDir(dir) {
  state.exportDir = dir || null;
  refreshExportStep();
  markExportStale();
}

function renderExportLog() {
  const result = state.lastExport;
  if (!result) {
    $("export-summary").textContent = "";
    $("export-result").textContent = t("export.logEmpty");
    return;
  }
  const names = Object.values(result.files).map((p) => p.split(/[\\/]/).pop());
  $("export-summary").textContent = `· ${t("export.done", { n: names.length, size: result.size, s: result.total_s })}`;
  const box = $("export-result");
  box.replaceChildren();
  const label = document.createElement("div");
  label.textContent = `${t("export.folder")} →`;
  const path = document.createElement("div");
  path.className = "path";
  path.textContent = result.out_dir;
  const list = document.createElement("ul");
  list.className = "files";
  for (const name of names) {
    const item = document.createElement("li");
    item.textContent = name;
    list.append(item);
  }
  const open = document.createElement("button");
  open.type = "button";
  open.className = "link";
  open.textContent = t("export.openFolder");
  open.addEventListener("click", () => postJson("/api/reveal", { path: result.out_dir }).catch((e) => showError(e.message)));
  box.append(label, path, open, list);
}

async function exportFull() {
  if (!canRun() || state.exporting) return;
  state.exporting = true;
  updateExportButtons();
  $("export-summary").textContent = `· ${t("export.running")}`;
  setStatus(t("export.running"));
  try {
    state.lastExport = await postJson("/api/export", exportBody());
    showError("");
    const { files, out_dir: dir } = state.lastExport;
    setStatus(t("status.exported", { n: Object.keys(files).length, dir }));
    toast(t("toast.files", { n: Object.keys(files).length }), "ok", { title: t("top.exported"), detail: dir,
      action: { label: t("prefs.openFolder"), run: () => workspace.reveal(dir) } });
  } catch (error) {
    showError(error.message);
    setStatus("");
  } finally {
    state.exporting = false;
    renderExportLog();
    await checkExportFresh();
  }
}

function cliQuote(text) { return /[\s"]/.test(text) ? `"${text.replaceAll('"', '\\"')}"` : text; }

// -p PRESET, then --set for every override that matters, then --macro: rebuilds state.params exactly.
function cliCommand() {
  const parts = ["pbrokkr-cli", "generate"];
  if (!procedural()) parts.push(cliQuote(state.upload ? state.upload.path : "INPUT"));
  if (state.presetName && state.presetName !== "default") parts.push("-p", state.presetName);
  for (const [key, value] of Object.entries(state.overrides)) {
    if (key === "output_prefix" && (value === currentStem() || value === "Texture")) continue;
    const without = { ...state.overrides };
    delete without[key];
    if (sameValue(effectiveParams(state.base, without, state.macros)[key], value)) continue;
    parts.push("--set", cliQuote(`${key}=${Array.isArray(value) ? value.join(",") : value}`));
  }
  for (const [name, value] of Object.entries(state.macros)) {
    parts.push("--macro", `${name}=${typeof value === "boolean" ? (value ? "on" : "off") : value}`);
  }
  return parts.join(" ");
}

function updateCli() { $("cli").value = cliCommand(); }

// ------------------------------------------------------------------------------------------------------------
// Running and the maps panel

let runTimer = null;
function scheduleRun() {
  clearTimeout(runTimer);
  runTimer = setTimeout(run, RUN_DEBOUNCE_MS);
}

async function run() {
  if (!canRun()) return;
  const sequence = ++state.runSequence;
  $("busy").hidden = false;
  try {
    const result = await postJson("/api/run", {
      upload_id: state.upload && !procedural() ? state.upload.id : null, params: state.params,
      preview_size: Number($("preview-size").value), profile_files: state.thumbSource === "profile",
    });
    if (sequence !== state.runSequence) return;  // a newer run is on its way
    showError("");
    state.lastResult = result;
    await viewer.setMaps(result.maps);
    renderWarnings(result.warnings);
    renderPlannedFiles();
    renderThumbs();
    renderStats();
  } catch (error) {
    if (sequence === state.runSequence) showError(error.message);
  } finally {
    if (sequence === state.runSequence) {
      $("busy").hidden = true;
      window.pbrgen.done += 1;
    }
  }
}

function setThumbSource(source) {
  state.thumbSource = source === "profile" ? "profile" : "pipeline";
  for (const button of document.querySelectorAll("#thumb-source button")) {
    button.classList.toggle("active", button.dataset.source === state.thumbSource);
  }
  if (state.thumbSource === "profile" && state.lastResult && !state.lastResult.profile_files) scheduleRun();
  else renderThumbs();
}

// Profile view: one thumbnail per file the export writes (names as written; RGBA files shown as RGB).
function renderProfileThumbs(files) {
  const names = Object.keys(files);
  if (!names.includes(state.selectedFile)) state.selectedFile = names[0];
  const container = $("thumbs");
  container.replaceChildren();
  for (const name of names) {
    const item = document.createElement("div");
    item.className = "thumb";
    item.dataset.file = name;
    item.classList.toggle("active", name === state.selectedFile);
    const image = document.createElement("img");
    image.alt = name;
    image.src = files[name];
    const label = document.createElement("div");
    label.className = "label";
    label.textContent = name;
    item.append(image, label);
    item.addEventListener("click", () => { state.selectedFile = name; renderThumbs(); });
    container.append(item);
  }
  $("map-preview").hidden = false;
  $("map-preview-image").src = files[state.selectedFile];
  $("map-preview-name").textContent = state.selectedFile;
}

function renderThumbs() {
  const result = state.lastResult;
  if (!result) return;
  if (state.thumbSource === "profile" && result.profile_files) {
    renderProfileThumbs(result.profile_files);
    return;
  }
  const names = Object.keys(result.maps).sort((a, b) => {
    const ia = THUMB_ORDER.indexOf(a), ib = THUMB_ORDER.indexOf(b);
    return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib);
  });
  if (!names.includes(state.selectedMap)) state.selectedMap = names.includes("height") ? "height" : names[0];
  const container = $("thumbs");
  container.replaceChildren();
  for (const name of names) {
    const item = document.createElement("div");
    item.className = "thumb";
    item.dataset.map = name;
    item.classList.toggle("active", name === state.selectedMap);
    const image = document.createElement("img");
    image.alt = name;
    image.src = result.maps[name];
    const label = document.createElement("div");
    label.className = "label";
    const seam = result.seam[name];
    label.innerHTML = "<span></span><span></span>";
    label.children[0].textContent = t(`map.${name}`);
    label.children[1].textContent = seam == null ? "" : seam.toFixed(2);
    label.children[1].title = "seam ratio";
    item.append(image, label);
    item.addEventListener("click", () => { state.selectedMap = name; renderThumbs(); });
    container.append(item);
  }
  $("map-preview").hidden = false;
  $("map-preview-image").src = result.maps[state.selectedMap];
  $("map-preview-name").textContent = t(`map.${state.selectedMap}`) +
    (state.selectedMap === "packed" ? " (RGB)" : "");
}

function renderStats() {
  const result = state.lastResult;
  if (!result) { $("stats").textContent = t("results.statsEmpty"); return; }
  const rows = Object.entries(result.timings).map(([k, v]) => `<tr><td>${k}</td><td>${(v * 1000).toFixed(0)} ms</td></tr>`);
  const cached = result.cached_stages.length ? result.cached_stages.join(", ") : t("stats.none");
  $("stats").innerHTML =
    `<table>${rows.join("")}` +
    `<tr><td><b>${t("stats.pipeline")}</b></td><td><b>${(result.total_s * 1000).toFixed(0)} ms</b></td></tr>` +
    `<tr><td>${t("stats.encode")}</td><td>${(result.encode_s * 1000).toFixed(0)} ms</td></tr></table>` +
    `<div>${t("stats.preview", { a: result.size, b: result.full_size })}</div>` +
    `<div>${t("stats.cached", { list: cached })}</div>`;
}

// Input warnings (pbrgen/diagnostics.py): a badge on the viewport and a box with the text and the suggestion.
function renderWarnings(warnings) {
  const list = warnings || [];
  const box = $("warnings");
  box.replaceChildren();
  box.hidden = list.length === 0;
  $("warn-badge").hidden = list.length === 0;
  for (const warning of list) {
    const text = document.createElement("p");
    const blur = warning.suggest ? warning.suggest.height_dequantize_blur : "";
    text.textContent = t(`warn.${warning.code}`, { levels: warning.levels, blur });
    box.append(text);
    if (warning.suggest) {
      const apply = document.createElement("button");
      apply.type = "button";
      apply.textContent = t("warn.apply");
      apply.addEventListener("click", () => { for (const [key, value] of Object.entries(warning.suggest)) setOverride(key, value); });
      box.append(apply);
    }
  }
  if (list.length) $("warn-badge").textContent = t(`warn.badge`);
}

function openZoom() {
  const files = state.thumbSource === "profile" ? state.lastResult?.profile_files : null;
  const url = files ? files[state.selectedFile] : state.lastResult?.maps[state.selectedMap];
  if (!url) return;
  $("zoom-title").textContent = t("zoom.title", { name: files ? state.selectedFile : t(`map.${state.selectedMap}`) });
  $("zoom-image").style.backgroundImage = `url(${url})`;
  $("zoom").showModal();
}

// ------------------------------------------------------------------------------------------------------------
// Language, URL, bindings

function updateUrl(values) {
  const url = new URL(window.location.href);
  for (const [key, value] of Object.entries(values)) url.searchParams.set(key, value);
  window.history.replaceState(null, "", url);
}

// The title bar's language button names the other language (EN while the interface is in Portuguese).
function showLangSwitch() {
  const other = language() === "pt" ? "en" : "pt";
  $("lang-switch").dataset.lang = other;
  $("lang-switch").textContent = other.toUpperCase();
}

// The theme button shows the look it switches to.
function showThemeSwitch() {
  $("theme-switch").replaceChildren(icon(document.documentElement.dataset.theme === "light" ? "moon" : "sun", 15));
}

function setLang(lang) {
  setLanguage(lang);
  storageSet("pbrgen.lang", language());
  showLangSwitch();
  applyI18n();
  if (advanced) {
    const helpOpen = [...advanced.helpOpen];
    advanced.build();
    for (const key of helpOpen) advanced.toggleHelp(key, true);
    applyFilter();
    buildMacros();
    buildExportMaps();
    buildProfiles();
    buildFields();
    workspace?.retitle();
    procBuiltFor = null;
    recompute();
    renderFileInfo();
    renderPlannedFiles();
    renderThumbs();
    renderStats();
    renderExportLog();
    renderWarnings(state.lastResult ? state.lastResult.warnings : []);
    showThemeSwitch();
  }
  updateUrl({ lang: language() });
}

function bindViewerBar() {
  const bindRange = (id, apply, format) => {
    const input = $(id);
    const output = input.nextElementSibling;
    const update = () => { output.textContent = format(Number(input.value)); apply(Number(input.value)); };
    input.addEventListener("input", update);
    update();
    return input;
  };
  bindRange("tiling", (v) => viewer.setTiling(v), (v) => `${v}x`);
  bindRange("displacement", (v) => viewer.setDisplacement(v), (v) => v.toFixed(3));
  bindRange("normal-scale", (v) => viewer.setNormalScale(v), (v) => v.toFixed(2));
  const az = bindRange("light-azimuth", (v) => viewer.setLight(v, viewer.elevation), (v) => `${v}°`);
  const el = bindRange("light-elevation", (v) => viewer.setLight(viewer.azimuth, v), (v) => `${v}°`);
  bindRange("light-intensity", (v) => viewer.setLightIntensity(v), (v) => v.toFixed(1));
  bindRange("env-intensity", (v) => viewer.setEnvironmentIntensity(v), (v) => v.toFixed(2));
  bindRange("exposure", (v) => viewer.setExposure(v), (v) => v.toFixed(2));
  viewer.onLightChange = (azimuth, elevation) => {
    az.value = Math.round(azimuth); az.nextElementSibling.textContent = `${Math.round(azimuth)}°`;
    el.value = Math.round(elevation); el.nextElementSibling.textContent = `${Math.round(elevation)}°`;
  };
  $("mesh").addEventListener("change", (e) => viewer.setMesh(e.target.value));
  $("wireframe").addEventListener("change", (e) => viewer.setWireframe(e.target.checked));
  for (const box of document.querySelectorAll("[data-map]")) {
    if (box.tagName === "INPUT") box.addEventListener("change", () => viewer.setEnabled(box.dataset.map, box.checked));
  }
  for (const tab of document.querySelectorAll(".vb-tabs button")) {
    tab.addEventListener("click", () => openViewerPanel(tab.classList.contains("active") ? null : tab.dataset.panel));
  }
}

function openViewerPanel(name) {
  for (const tab of document.querySelectorAll(".vb-tabs button")) tab.classList.toggle("active", tab.dataset.panel === name);
  for (const panel of document.querySelectorAll(".vb-panel")) panel.hidden = panel.dataset.panel !== name;
}

function bindInputs() {
  const drop = $("drop");
  drop.addEventListener("click", () => $("file").click());
  drop.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") $("file").click(); });
  $("file").addEventListener("change", (e) => uploadFile(e.target.files[0]));
  drop.addEventListener("dragover", (e) => { e.preventDefault(); drop.classList.add("over"); });
  drop.addEventListener("dragleave", () => drop.classList.remove("over"));
  drop.addEventListener("drop", (e) => {
    e.preventDefault(); e.stopPropagation(); drop.classList.remove("over");
    if (!workspace?.dropMaterial(e)) uploadFile(e.dataTransfer.files[0]);
  });
  document.body.addEventListener("dragover", (e) => e.preventDefault());
  // A drop anywhere: an image file becomes the input; a card dragged from the Library loads that material.
  document.body.addEventListener("drop", (e) => {
    e.preventDefault();
    if (!workspace?.dropMaterial(e)) uploadFile(e.dataTransfer.files[0]);
  });

  for (const card of document.querySelectorAll("#kind-cards .card")) {
    card.addEventListener("click", () => setOverride("input_kind", card.dataset.kind));
  }
  $("preset-load").addEventListener("click", async () => {
    const name = $("preset-list").value;
    try { loadPreset(name, (await api(`/api/presets/${encodeURIComponent(name)}`)).params); }
    catch (error) { showError(error.message); }
  });
  for (const button of document.querySelectorAll("#mode-switch button")) {
    button.addEventListener("click", () => { setMode(button.dataset.mode); if (state.mode === "advanced") applyFilter(); });
  }
  $("lang-switch").addEventListener("click", (e) => setLang(e.currentTarget.dataset.lang));
  $("macros-reset").addEventListener("click", () => { state.macros = {}; recompute(); });
  $("param-search").addEventListener("input", () => { state.macroFilter = null; applyFilter(); });
  $("macro-filter-clear").addEventListener("click", () => { state.macroFilter = null; applyFilter(); });
  $("reset-all").addEventListener("click", resetAll);

  $("export-profile").addEventListener("change", (e) => setOverride("export_profile", e.target.value));
  $("proc-generator").addEventListener("change", (e) => setOverride("proc_generator", e.target.value));
  $("proc-seed").addEventListener("change", (e) => setOverride("proc_seed", Math.max(0, Math.round(Number(e.target.value) || 0))));
  $("proc-roll").addEventListener("click", () => setOverride("proc_seed", Math.floor(Math.random() * 10000)));
  $("proc-layers").addEventListener("change", (e) => setOverride("proc_layers", e.target.value.trim()));
  $("export-convention").addEventListener("change", (e) => setOverride("normal_convention", e.target.value));
  $("export-size").addEventListener("change", (e) => setOverride("resize", Number(e.target.value)));
  $("export-bits").addEventListener("change", (e) => setOverride("height_bits", Number(e.target.value)));
  $("export-height-format").addEventListener("change", (e) => setOverride("height_format", e.target.value));
  for (const [id, key] of [["physical-tile", "tile_size_m"], ["physical-height", "height_range_m"]]) {
    $(id).addEventListener("change", (e) => setOverride(key, Math.max(0, Number(e.target.value) || 0)));
  }
  $("export-prefix").addEventListener("change", (e) => setOverride("output_prefix", e.target.value.trim() || "Texture"));
  $("material-save").addEventListener("click", () => workspace.saveMaterialAs());
  $("export-dir-choose").addEventListener("click", () => workspace.chooseExportDir());
  $("export-dir-reset").addEventListener("click", () => setExportDir(null));
  $("palette-open").addEventListener("click", () => workspace.shell.palette());
  $("error").addEventListener("click", () => showError(""));
  $("preview-size").addEventListener("change", scheduleRun);
  $("export").addEventListener("click", exportFull);
  $("export-go").addEventListener("click", exportFull);
  for (const button of document.querySelectorAll("#thumb-source button")) {
    button.addEventListener("click", () => setThumbSource(button.dataset.source));
  }
  $("warn-badge").addEventListener("click", () => { workspace.revealPanel("maps"); $("warnings").scrollIntoView({ behavior: "smooth" }); });
  $("map-preview-image").addEventListener("click", openZoom);
  $("map-zoom").addEventListener("click", openZoom);
  $("zoom-close").addEventListener("click", () => $("zoom").close());
  $("zoom").addEventListener("click", (e) => { if (e.target === $("zoom")) $("zoom").close(); });
}

// Hook for tests and screenshots: window.pbrgen.done is the number of finished preview runs.
window.pbrgen = { state, viewer, done: 0, applyMacros, effectiveParams, MACROS, get advanced() { return advanced; },
                  get workspace() { return workspace; } };

async function copyCli() {
  updateCli();
  try { await navigator.clipboard.writeText($("cli").value); } catch { $("cli").select(); }
  setStatus(t("top.copied"));
  toast(t("top.copied"), "ok");
}

// URL options: ?upload=<id> reopens an upload of this server session, ?preset=<name>, ?mode=simple|advanced,
// ?lang=pt|en, ?profile=<export profile>, ?m_<macro>=<value> sets a macro, ?q=<search>, ?help=<param> opens its help, ?panel=mesh|light|display,
// ?theme=dark|light|system for this visit (web/look.js), ?welcome=1 opens the welcome window, ?area= and the panel options are in web/workspace.js,
// ?mesh=sphere&tiling=2&az=150&el=20&displace=0.08 set the viewer.
async function init() {
  const query = new URLSearchParams(window.location.search);
  setLanguage(query.get("lang") || storageGet("pbrgen.lang") || "pt");
  showLangSwitch();
  applyI18n();
  applyIcons();
  applyLook();
  onLook((theme) => { viewer.setBackground(VIEW_BACKGROUND[theme]); showThemeSwitch(); });
  [state.schema, state.profiles, state.settings] = await Promise.all([api("/api/params"), api("/api/profiles"),
                                                                     api("/api/settings")]);
  buildProfiles();
  renderPlannedFiles();
  state.defaults = Object.fromEntries(Object.entries(state.schema).map(([key, info]) => [key, clone(info.default)]));
  state.base = clone(state.defaults);
  advanced = new AdvancedPanel($("groups"), state.schema, {
    onChange: setOverride,
    onReset: resetKey,
    onResetGroup: (keys) => { for (const key of keys) resetKey(key, false); recompute(); },
    onError: showError,
  });
  advanced.build();
  buildFields();
  workspace = initWorkspace({
    state, viewer, setStatus, showError, setUpload, uploadFile, loadPreset, exportFull, setExportDir, copyCli, canRun,
    currentStem, renderFileInfo, refreshExportStep, resetAll, resetMacros: () => { state.macros = {}; recompute(); },
    setMode: (mode) => { setMode(mode); if (state.mode === "advanced") applyFilter(); }, setLang,
    snapshotKey, markSaved, flushDraft, recoverDraft, startProcedural,
  });
  window.addEventListener("pagehide", () => {
    if (!state.dirty || snapshotKey() === draftKey) return;
    navigator.sendBeacon?.("/api/draft", new Blob([JSON.stringify(draftBody())], { type: "application/json" }));
  });
  bindViewerBar();
  bindInputs();
  setMode(query.get("mode") || storageGet("pbrgen.mode") || "simple");

  const preset = query.get("preset");
  if (preset) {
    const { params } = await api(`/api/presets/${encodeURIComponent(preset)}`);
    state.base = { ...clone(state.defaults), ...params };
    state.presetName = preset;
    state.kindChosen = "input_kind" in params;
  }
  for (const macro of MACROS) {
    const raw = query.get(`m_${macro.name}`);
    if (raw === null) continue;
    state.macros[macro.name] = macro.type === "bool" ? ["1", "true", "on"].includes(raw) : Number(raw);
  }
  if (query.get("profile") && query.get("profile") in state.profiles) state.overrides.export_profile = query.get("profile");
  recompute();
  renderFileInfo();  // a procedural preset has no image: the title bar says so
  await refreshPresets(preset || "default");
  for (const [id, key] of [["mesh", "mesh"], ["tiling", "tiling"], ["light-azimuth", "az"], ["light-elevation", "el"],
                           ["displacement", "displace"]]) {
    if (query.has(key)) { $(id).value = query.get(key); $(id).dispatchEvent(new Event(id === "mesh" ? "change" : "input")); }
  }
  if (query.get("panel")) openViewerPanel(query.get("panel"));
  if (query.get("q")) { $("param-search").value = query.get("q"); applyFilter(); }
  if (query.get("help")) advanced.openHelp(query.get("help"));
  if (query.get("upload")) {
    try { setUpload(await api(`/api/uploads/${encodeURIComponent(query.get("upload"))}`)); }
    catch (error) { showError(error.message); }
  }
  // What the address opened is the start, not an edit: the draft of the last run is only replaced by real work.
  markSaved();
  const draft = await api("/api/draft").catch(() => ({ exists: false }));
  state.draftExists = draft.exists;
  if (workspace.welcomeAtStart()) workspace.welcome();
  else if (draft.exists && query.has("upload") && !query.has("preset")) {
    toast(draft.name || "", "info", { title: t("draft.found"), action: { label: t("draft.recover"), run: () => recoverDraft().catch((e) => showError(e.message)) } });
  }
}

init().catch((error) => showError(t("error.startup", { msg: error.message })));

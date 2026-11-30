// pbrgen web UI: builds the controls from /api/params, runs previews through /api/run, shows them in the viewer.
import { Viewer } from "./viewer.js";

const $ = (id) => document.getElementById(id);
const RUN_DEBOUNCE_MS = 150;
const THUMB_ORDER = ["albedo", "height", "normal", "ao", "curvature", "cavity", "roughness", "smoothness", "mask",
                     "packed"];

const state = {
  schema: {},        // key -> {default, doc, choices, type, group, range}
  params: {},        // current values
  upload: null,      // {id, name, stem, path, width, height}
  runSequence: 0,    // drops stale responses
  lastMaps: {},
  controls: {},      // key -> {set(value), element}
};

const viewer = new Viewer($("viewport"));

// ------------------------------------------------------------------------------------------------------------
// API

async function api(path, options = {}) {
  const response = await fetch(path, options);
  const data = await response.json().catch(() => ({ error: `HTTP ${response.status}` }));
  if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`);
  return data;
}

const postJson = (path, body) => api(path, {
  method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
});

function showError(message) {
  const box = $("error");
  box.hidden = !message;
  box.textContent = message || "";
}

// ------------------------------------------------------------------------------------------------------------
// Controls generated from the schema

function sameValue(a, b) { return JSON.stringify(a) === JSON.stringify(b); }

function makeControl(key, info) {
  const wrap = document.createElement("div");
  wrap.className = "control";
  wrap.title = info.doc;
  const name = document.createElement("span");
  name.className = "name";
  name.textContent = key.replace(/^(input|seam|photo|height|normal|ao|curvature|cavity|roughness|mask|pack)_/, "");
  const reset = document.createElement("button");
  reset.type = "button";
  reset.className = "reset";
  reset.textContent = "reset";
  reset.title = `Reset to ${JSON.stringify(info.default)}`;
  const editor = document.createElement("div");
  editor.className = "editor";
  wrap.append(name, reset, editor);

  let set;  // updates the editor from a value without firing a change
  const commit = (value) => setParam(key, value);

  if (info.choices) {
    const select = document.createElement("select");
    for (const choice of info.choices) select.add(new Option(String(choice), String(choice)));
    select.addEventListener("change", () => commit(info.type === "int" ? Number(select.value) : select.value));
    editor.append(select);
    set = (v) => { select.value = String(v); };
  } else if (info.type === "bool") {
    const box = document.createElement("input");
    box.type = "checkbox";
    box.addEventListener("change", () => commit(box.checked));
    editor.append(box);
    set = (v) => { box.checked = !!v; };
  } else if (info.type === "int" || info.type === "float") {
    const [min, max, step] = info.range || [0, 10, info.type === "int" ? 1 : 0.01];
    const range = document.createElement("input");
    range.type = "range";
    Object.assign(range, { min, max, step });
    const number = document.createElement("input");
    number.type = "number";
    number.step = step;
    const parse = (text) => (info.type === "int" ? Math.round(Number(text)) : Number(text));
    range.addEventListener("input", () => { number.value = range.value; commit(parse(range.value)); });
    number.addEventListener("change", () => {
      if (number.value === "" || Number.isNaN(Number(number.value))) return;
      range.value = number.value;
      commit(parse(number.value));
    });
    editor.append(range, number);
    set = (v) => { range.value = v; number.value = v; };
  } else if (info.type === "list") {
    const text = document.createElement("input");
    text.type = "text";
    text.placeholder = "comma-separated numbers";
    text.addEventListener("change", () => {
      const values = text.value.split(",").map((s) => s.trim()).filter(Boolean).map(Number);
      if (values.some(Number.isNaN)) { showError(`${key}: numbers only`); return; }
      commit(values);
    });
    editor.append(text);
    set = (v) => { text.value = (v || []).join(", "); };
  } else {
    const text = document.createElement("input");
    text.type = "text";
    text.spellcheck = false;
    text.addEventListener("change", () => commit(text.value));
    editor.append(text);
    set = (v) => { text.value = v ?? ""; };
  }

  reset.addEventListener("click", () => { set(info.default); commit(structuredClone(info.default)); });
  return { element: wrap, set };
}

function buildControls() {
  const groups = {};
  for (const [key, info] of Object.entries(state.schema)) {
    (groups[info.group] ||= []).push(key);
  }
  const container = $("groups");
  container.replaceChildren();
  for (const [group, keys] of Object.entries(groups)) {
    const details = document.createElement("details");
    details.className = "group";
    details.open = ["Input", "Seam", "Height", "Normal"].includes(group);
    details.innerHTML = `<summary>${group} <span class="count">(${keys.length})</span></summary>`;
    const body = document.createElement("div");
    body.className = "group-body";
    for (const key of keys) {
      const control = makeControl(key, state.schema[key]);
      state.controls[key] = control;
      body.append(control.element);
    }
    details.append(body);
    container.append(details);
  }
}

function refreshControl(key) {
  const control = state.controls[key];
  control.set(state.params[key]);
  control.element.classList.toggle("changed", !sameValue(state.params[key], state.schema[key].default));
}

function setParam(key, value) {
  state.params[key] = value;
  refreshControl(key);
  if (key === "normal_convention") viewer.setFlipGreen(value === "directx");
  $("convention-note").hidden = state.params.normal_convention !== "directx";
  updateCli();
  scheduleRun();
}

function applyParams(values) {
  state.params = structuredClone(Object.fromEntries(
    Object.entries(state.schema).map(([key, info]) => [key, info.default])));
  for (const [key, value] of Object.entries(values || {})) {
    if (key in state.schema) state.params[key] = value;
  }
  for (const key of Object.keys(state.schema)) refreshControl(key);
  viewer.setFlipGreen(state.params.normal_convention === "directx");
  $("convention-note").hidden = state.params.normal_convention !== "directx";
  updateCli();
  scheduleRun();
}

// ------------------------------------------------------------------------------------------------------------
// Running

let runTimer = null;
function scheduleRun() {
  clearTimeout(runTimer);
  runTimer = setTimeout(run, RUN_DEBOUNCE_MS);
}

async function run() {
  if (!state.upload) return;
  const sequence = ++state.runSequence;
  $("busy").hidden = false;
  try {
    const result = await postJson("/api/run", {
      upload_id: state.upload.id, params: state.params, preview_size: Number($("preview-size").value),
    });
    if (sequence !== state.runSequence) return;  // a newer run is on its way
    showError("");
    state.lastMaps = result.maps;
    await viewer.setMaps(result.maps);
    renderThumbs(result);
    renderStats(result);
  } catch (error) {
    if (sequence === state.runSequence) showError(error.message);
  } finally {
    if (sequence === state.runSequence) {
      $("busy").hidden = true;
      window.pbrgen.done += 1;
    }
  }
}

function renderThumbs(result) {
  const container = $("thumbs");
  container.replaceChildren();
  const names = Object.keys(result.maps).sort((a, b) => {
    const ia = THUMB_ORDER.indexOf(a), ib = THUMB_ORDER.indexOf(b);
    return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib);
  });
  for (const name of names) {
    const item = document.createElement("div");
    item.className = "thumb";
    const seam = result.seam[name];
    const label = name === "packed" ? "packed (RGB)" : name;
    item.innerHTML = `<img alt="${name}"><div class="label"><span>${label}</span>` +
      `<span>${seam == null ? "" : "seam " + seam.toFixed(2)}</span></div>`;
    item.querySelector("img").src = result.maps[name];
    item.addEventListener("click", () => openZoom(name, result.maps[name]));
    container.append(item);
  }
}

function renderStats(result) {
  const rows = Object.entries(result.timings).map(([k, v]) => `<tr><td>${k}</td><td>${(v * 1000).toFixed(0)} ms</td></tr>`);
  const cached = result.cached_stages.length ? result.cached_stages.join(", ") : "none";
  $("stats").innerHTML =
    `<table>${rows.join("")}` +
    `<tr><td><b>pipeline</b></td><td><b>${(result.total_s * 1000).toFixed(0)} ms</b></td></tr>` +
    `<tr><td>png encode</td><td>${(result.encode_s * 1000).toFixed(0)} ms</td></tr></table>` +
    `<div>preview ${result.size} px (export ${result.full_size} px)</div><div>cached: ${cached}</div>`;
}

function openZoom(name, url) {
  $("zoom-title").textContent = `${name} — 2x2 tiled`;
  $("zoom-image").style.backgroundImage = `url(${url})`;
  $("zoom").showModal();
}

// ------------------------------------------------------------------------------------------------------------
// Input, presets, export, CLI

async function uploadFile(file) {
  if (!file) return;
  $("input-info").textContent = `uploading ${file.name}…`;
  try {
    setUpload(await api("/api/upload", { method: "POST", headers: { "X-Filename": file.name }, body: file }));
  } catch (error) {
    $("input-info").textContent = "upload failed";
    showError(error.message);
  }
}

async function refreshPresets(select) {
  const { presets } = await api("/api/presets");
  const list = $("preset-list");
  list.replaceChildren(...presets.map((name) => new Option(name, name)));
  if (select && presets.includes(select)) list.value = select;
}

function cliQuote(text) { return /[\s"]/.test(text) ? `"${text.replaceAll('"', '\\"')}"` : text; }

function cliCommand() {
  const input = state.upload ? state.upload.path : "INPUT";
  const parts = ["pbrgen", "generate", cliQuote(input)];
  for (const [key, info] of Object.entries(state.schema)) {
    let value = state.params[key];
    if (sameValue(value, info.default)) continue;
    if (key === "output_prefix" && state.upload && value === state.upload.stem) continue;
    if (Array.isArray(value)) value = value.join(",");
    parts.push("--set", cliQuote(`${key}=${value}`));
  }
  return parts.join(" ");
}

function updateCli() { $("cli").value = cliCommand(); }

async function exportFull() {
  if (!state.upload) return;
  $("export").disabled = true;
  $("export-result").textContent = "exporting…";
  try {
    const result = await postJson("/api/export", { upload_id: state.upload.id, params: state.params });
    // One folder line, then file names only: full paths for every file pushed the thumbnails off screen.
    const names = Object.values(result.files).map((p) => p.split(/[\\/]/).pop());
    $("export-result").innerHTML = `<div>${result.size} px in ${result.total_s} s →</div>` +
      `<div class="path">${result.out_dir}</div><div class="files">${names.join(", ")}</div>`;
  } catch (error) {
    $("export-result").textContent = "";
    showError(error.message);
  } finally {
    $("export").disabled = false;
  }
}

function bindViewerBar() {
  const bindRange = (id, apply, format = (v) => v) => {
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
    box.addEventListener("change", () => viewer.setEnabled(box.dataset.map, box.checked));
  }
}

function bindInputs() {
  const drop = $("drop");
  drop.addEventListener("click", () => $("file").click());
  drop.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") $("file").click(); });
  $("file").addEventListener("change", (e) => uploadFile(e.target.files[0]));
  drop.addEventListener("dragover", (e) => { e.preventDefault(); drop.classList.add("over"); });
  drop.addEventListener("dragleave", () => drop.classList.remove("over"));
  drop.addEventListener("drop", (e) => {
    e.preventDefault();
    drop.classList.remove("over");
    uploadFile(e.dataTransfer.files[0]);
  });
  document.body.addEventListener("dragover", (e) => e.preventDefault());
  document.body.addEventListener("drop", (e) => { e.preventDefault(); uploadFile(e.dataTransfer.files[0]); });

  $("preset-load").addEventListener("click", async () => {
    try {
      const { params } = await api(`/api/presets/${encodeURIComponent($("preset-list").value)}`);
      applyParams(params);
    } catch (error) { showError(error.message); }
  });
  $("preset-save").addEventListener("click", async () => {
    const name = $("preset-name").value.trim();
    if (!name) { showError("type a preset name"); return; }
    const overwrite = $("preset-overwrite").checked ? "?overwrite=1" : "";
    const params = { ...state.params };
    if (state.upload && params.output_prefix === state.upload.stem) delete params.output_prefix;
    try {
      await postJson(`/api/presets/${encodeURIComponent(name)}${overwrite}`, { params });
      await refreshPresets(name);
      showError("");
    } catch (error) { showError(error.message); }
  });
  $("preview-size").addEventListener("change", scheduleRun);
  $("export").addEventListener("click", exportFull);
  $("copy-cli").addEventListener("click", async () => {
    updateCli();
    try { await navigator.clipboard.writeText($("cli").value); } catch { $("cli").select(); }
  });
  $("zoom-close").addEventListener("click", () => $("zoom").close());
  $("zoom").addEventListener("click", (e) => { if (e.target === $("zoom")) $("zoom").close(); });
}

// Hook for tests and screenshots: window.pbrgen.done is the number of finished preview runs.
window.pbrgen = { state, viewer, done: 0 };

function setUpload(info) {
  state.upload = info;
  $("input-info").textContent = `${info.name} — ${info.width}x${info.height}, ${info.channels} ch`;
  $("export").disabled = false;
  $("copy-cli").disabled = false;
  const url = new URL(window.location.href);
  url.searchParams.set("upload", info.id);  // a reload keeps the input
  window.history.replaceState(null, "", url);
  updateCli();
  scheduleRun();
}

async function init() {
  state.schema = await api("/api/params");
  buildControls();
  bindViewerBar();
  bindInputs();
  // URL options: ?upload=<id> reopens an upload of this server session, ?preset=<name> loads a preset,
  // ?mesh=sphere&tiling=2 set the viewer.
  const query = new URLSearchParams(window.location.search);
  const preset = query.get("preset");
  applyParams(preset ? (await api(`/api/presets/${encodeURIComponent(preset)}`)).params : {});
  await refreshPresets(preset || "default");
  for (const [id, key] of [["mesh", "mesh"], ["tiling", "tiling"], ["light-azimuth", "az"], ["light-elevation", "el"],
                           ["displacement", "displace"]]) {
    if (query.has(key)) { $(id).value = query.get(key); $(id).dispatchEvent(new Event(id === "mesh" ? "change" : "input")); }
  }
  if (query.get("upload")) {
    try { setUpload(await api(`/api/uploads/${encodeURIComponent(query.get("upload"))}`)); }
    catch (error) { showError(`${error.message}`); }
  }
}

init().catch((error) => showError(`startup failed: ${error.message}`));

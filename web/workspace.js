// The workspace around the three steps: dock panels and layouts, the menu bar / command palette / shortcuts, the
// Library panel, and the flows that touch files (open an image or a material, save a material, choose the export
// folder, preferences). web/app.js owns the parameters and the pipeline calls and hands in what this module needs.
import { api, postJson } from "./api.js";
import { Dock } from "./dock.js";
import { confirmDialog, el, fileDialog, openDialog, promptDialog, saveMaterialDialog } from "./dialogs.js";
import { feedbackDialog } from "./feedback.js";
import { language, t } from "./i18n.js";
import { PANELS, PRESETS, addPanel, checkLayout, layoutFile, loadLayout, parseLayoutFile, removePanel } from "./layout.js";
import { LibraryPanel, MATERIAL_DRAG_TYPE } from "./library.js";
import { Shell } from "./shell.js";

const $ = (id) => document.getElementById(id);
const IMAGE_EXTENSIONS = [".png", ".jpg", ".jpeg", ".tga", ".tif", ".tiff", ".bmp", ".webp"];
const LAYOUT_KEY = "pbrgen.layout";
const PANEL_ELEMENTS = { input: "step-input", adjust: "step-adjust", export: "step-export", viewport: "viewport-wrap",
                         maps: "panel-maps", library: "panel-library", log: "panel-log" };
const folderOf = (path) => path.replace(/[\\/][^\\/]*$/, "");

function storageGet(key) { try { return localStorage.getItem(key); } catch { return null; } }
function storageSet(key, value) { try { localStorage.setItem(key, value); } catch { /* private window */ } }

export function initWorkspace(app) {
  const { state } = app;
  let savedLayouts = [];  // [{ name, file, data }] from <library>/layouts
  let lastDir = "";       // the folder the file dialogs were last used in

  // ---- dock ----------------------------------------------------------------------------------------------------
  const panels = Object.fromEntries(PANELS.map((id) => [id, { element: $(PANEL_ELEMENTS[id]), title: () => t(`panel.${id}`) }]));
  for (const [id, panel] of Object.entries(panels)) { panel.element.classList.add("dock-panel"); panel.element.dataset.panel = id; }
  const dock = new Dock($("dock"), panels, (layout) => storageSet(LAYOUT_KEY, JSON.stringify(layout)));
  let stored = null;
  try { stored = JSON.parse(storageGet(LAYOUT_KEY)); } catch { /* not JSON: the default */ }
  // URL options (screenshots, links): ?layout=default|classic|compare, ?show=export,library brings those panels to
  // the front, ?cmd=<command id> runs a command once the first preview is there (e.g. cmd=palette, cmd=saveAs).
  const query = new URLSearchParams(window.location.search);
  const preset = query.get("layout");
  dock.setLayout(PRESETS[preset] ? PRESETS[preset]() : loadLayout(stored));
  for (const id of (query.get("show") || "").split(",")) if (PANELS.includes(id)) dock.setLayout(addPanel(dock.layout, id));
  $("panel-source").remove();

  const applyLayout = (layout) => dock.change(layout);
  function showPanel(id) { dock.change(addPanel(dock.layout, id)); }
  function togglePanel(id) {
    if (!dock.has(id)) { showPanel(id); return; }
    const next = removePanel(dock.layout, id);
    if (next) dock.change(next);
  }

  async function refreshLayouts() {
    try { savedLayouts = (await api("/api/layouts")).layouts; } catch { savedLayouts = []; }
  }

  async function saveLayoutAs() {
    const name = await promptDialog(t("layout.saveTitle"), t("layout.name"));
    if (!name) return;
    try {
      const saved = await postJson("/api/layouts", { name, layout: layoutFile(name, dock.layout) });
      await refreshLayouts();
      app.setStatus(t("status.layoutSaved", { file: saved.file }));
    } catch (error) { app.showError(error.message); }
  }

  function useLayoutFile(raw) {
    const parsed = parseLayoutFile(raw);
    if (!parsed.ok) { app.showError(t(`layout.bad.${parsed.error}`)); return null; }
    applyLayout(parsed.layout);
    return parsed;
  }

  async function importLayout() {
    const path = await fileDialog({ mode: "open", title: t("layout.importTitle"), ext: [".json"], startDir: lastDir });
    if (!path) return;
    lastDir = folderOf(path);
    try {
      const parsed = useLayoutFile((await postJson("/api/layouts/import", { path })).data);
      if (!parsed) return;
      await postJson("/api/layouts", { name: parsed.name, layout: layoutFile(parsed.name, parsed.layout) });
      await refreshLayouts();
      app.setStatus(t("status.layoutImported", { name: parsed.name }));
    } catch (error) { app.showError(error.message); }
  }

  async function exportLayout() {
    const path = await fileDialog({ mode: "save", title: t("layout.exportTitle"), ext: [".json"], startDir: lastDir,
                                    name: "layout.json" });
    if (!path) return;
    lastDir = folderOf(path);
    const name = path.split("/").pop().replace(/\.json$/i, "");
    try {
      await postJson("/api/layouts/export", { path, layout: layoutFile(name, dock.layout) });
      app.setStatus(t("status.layoutExported", { file: path }));
    } catch (error) { app.showError(error.message); }
  }

  function manageLayouts() {
    let list;
    const draw = () => {
      list.replaceChildren(...(savedLayouts.length ? savedLayouts.map((item) => el("div", { class: "manage-row", dataset: { layout: item.name } },
        el("span", { class: "grow", textContent: item.name, title: item.file }),
        el("button", { type: "button", textContent: t("layout.apply"), onclick: () => useLayoutFile(item.data) }),
        el("button", { type: "button", textContent: t("layout.rename"), onclick: async () => {
          const to = await promptDialog(t("layout.rename"), t("layout.name"), item.name);
          if (!to || to === item.name) return;
          try { await postJson("/api/layouts/rename", { name: item.name, to }); await refreshLayouts(); draw(); }
          catch (error) { app.showError(error.message); }
        } }),
        el("button", { type: "button", textContent: t("layout.delete"), onclick: async () => {
          if (!await confirmDialog(t("layout.delete"), t("layout.deleteAsk", { name: item.name }), t("layout.delete"))) return;
          try { await postJson("/api/layouts/delete", { name: item.name }); await refreshLayouts(); draw(); }
          catch (error) { app.showError(error.message); }
        } }))) : [el("div", { class: "muted small pad", textContent: t("layout.none") })]));
    };
    openDialog({
      title: t("layout.manage"), id: "layouts-dialog",
      build: () => {
        list = el("div", { class: "manage-list" });
        draw();
        return el("div", {}, list, el("div", { class: "muted small", textContent: t("layout.where", { dir: `${state.settings.library}/layouts` }) }));
      },
      buttons: [{ label: t("dlg.close"), primary: true, value: true }],
    });
  }

  // ---- files ---------------------------------------------------------------------------------------------------

  async function openImage() {
    const path = await fileDialog({ mode: "open", title: t("file.openImage"), ext: IMAGE_EXTENSIONS, startDir: lastDir });
    if (!path) return;
    lastDir = folderOf(path);
    try {
      app.setUpload(await postJson("/api/open-image", { path }));
      app.showError("");
      app.setStatus(t("status.opened", { file: path }));
    } catch (error) { app.showError(error.message); }
  }

  // target: { path } (a material or preset file anywhere) or { example } (a bundled preset, read-only).
  async function openMaterial(target) {
    try {
      const result = await postJson("/api/materials/open", target);
      state.material = { name: result.name, path: result.path, example: result.example };
      // The CLI line names what was opened: a bundled preset by name, a file by its path.
      app.loadPreset(result.example && !result.path ? result.name : result.path, result.params);
      if (result.upload) app.setUpload(result.upload);
      app.renderFileInfo();
      app.showError("");
      app.setStatus(t("status.opened", { file: result.path || result.name }));
    } catch (error) { app.showError(error.message); }
  }

  async function openMaterialDialog() {
    const path = await fileDialog({ mode: "open", title: t("file.openMaterial"), ext: [".json"],
                                    startDir: lastDir || `${state.settings.library}/materials` });
    if (!path) return;
    lastDir = folderOf(path);
    await openMaterial({ path });
  }

  async function writeMaterial(body, name) {
    const params = { ...state.params };
    try {
      const saved = await postJson("/api/materials/save", {
        ...body, params, upload_id: state.upload && state.params.input_kind !== "procedural" ? state.upload.id : null,
      });
      state.material = { name: saved.name, path: saved.path, example: false, category: body.category };
      app.renderFileInfo();
      app.showError("");
      app.setStatus(t("status.saved", { file: saved.path }));
      await library.refresh();
      return saved;
    } catch (error) {
      app.showError(error.status === 409 ? t("save.exists") : error.message);
      return null;
    }
  }

  async function saveMaterialAs() {
    if (!app.canRun()) { app.showError(t("save.needInput")); return; }
    const listing = await api("/api/library");
    const current = state.material && !state.material.example ? state.material : null;
    const choice = await saveMaterialDialog({ library: listing, name: current?.name || app.currentStem(),
                                              category: current?.category || "" });
    if (!choice) return;
    if (choice.elsewhere) {
      const path = await fileDialog({ mode: "save", title: t("save.elsewhereTitle"), ext: [".json"], startDir: lastDir,
                                      name: `${choice.name || app.currentStem()}.json` });
      if (!path) return;
      lastDir = folderOf(path);
      await writeMaterial({ path, overwrite: true }, choice.name);  // the file dialog already asked before replacing
      return;
    }
    await writeMaterial({ category: choice.category, name: choice.name, overwrite: choice.overwrite }, choice.name);
  }

  // Ctrl+S: back into the file being edited; a new material or an example asks where.
  async function saveMaterial() {
    const current = state.material;
    if (current && current.path && !current.example) await writeMaterial({ path: current.path, overwrite: true }, current.name);
    else await saveMaterialAs();
  }

  async function chooseExportDir() {
    const path = await fileDialog({ mode: "folder", title: t("export.dirTitle"),
                                    startDir: state.exportDir || state.settings.exports });
    if (path) app.setExportDir(path);
    return path;
  }

  const reveal = (path) => postJson("/api/reveal", { path }).catch((error) => app.showError(error.message));

  // ---- preferences, about, shortcuts ---------------------------------------------------------------------------

  function preferences() {
    let folder, note;
    const settings = state.settings;
    openDialog({
      title: t("prefs.title"), id: "prefs-dialog",
      build: () => {
        folder = el("input", { type: "text", id: "prefs-library", value: settings.library, spellcheck: false });
        note = el("div", { class: "muted small", textContent: settings.library_fixed ? t("prefs.libraryFixed") : "" });
        const language_ = el("select", { id: "prefs-lang", onchange: (event) => app.setLang(event.target.value) },
          el("option", { value: "pt", textContent: "Português (Brasil)" }), el("option", { value: "en", textContent: "English" }));
        language_.value = language();
        return el("div", { class: "form" },
          el("div", { class: "field" }, el("span", { class: "label", textContent: t("prefs.library") }),
            el("div", { class: "dir-row" }, folder,
              el("button", { type: "button", textContent: t("export.dirChoose"), onclick: async () => {
                const path = await fileDialog({ mode: "folder", title: t("prefs.library"), startDir: folder.value });
                if (path) folder.value = path;
              } }),
              el("button", { type: "button", class: "link", textContent: t("prefs.useDefault"), onclick: () => { folder.value = settings.library_default; } }))),
          el("div", { class: "muted small", textContent: t("prefs.libraryHelp") }),
          el("pre", { class: "tree small", textContent: t("prefs.tree") }), note,
          el("label", { class: "field" }, el("span", { class: "label", textContent: t("prefs.language") }), language_),
          el("div", { class: "muted small", textContent: t("prefs.languageHelp") }),
          el("div", { class: "muted small", textContent: t("prefs.settingsFile", { file: settings.settings_file }) }));
      },
      buttons: [
        { label: t("dlg.cancel"), value: null },
        { label: t("prefs.save"), primary: true, id: "prefs-save", run: async () => {
          const wanted = folder.value.trim().replace(/\\/g, "/");
          if (wanted === settings.library) return true;
          try {
            state.settings = await postJson("/api/settings", { library: wanted });
            refreshStatusBar();
            app.refreshExportStep();
            await Promise.all([library.refresh(), refreshLayouts()]);
            app.setStatus(t("status.library", { dir: state.settings.library }));
            return true;
          } catch (error) { note.textContent = error.message; note.className = "error small"; return undefined; }
        } },
      ],
    });
  }

  function about() {
    openDialog({
      title: t("about.title"), id: "about-dialog",
      build: () => el("div", { class: "about" },
        el("div", { class: "about-name" }, el("span", { class: "logo-mark big" }), el("span", { textContent: state.settings.name })),
        el("div", { class: "about-tagline", textContent: t("about.tagline") }),
        el("p", { textContent: t("about.what") }),
        el("p", { textContent: t("about.name") }),
        el("p", { class: "muted small", textContent: t("about.version", { v: state.settings.version }) }),
        el("p", { class: "muted small", textContent: t("about.by") })),
      buttons: [{ label: t("dlg.close"), primary: true, value: true }],
    });
  }

  async function feedback() {
    const result = await feedbackDialog({ version: state.settings.version });
    if (result?.sent) app.setStatus(t(result.status === 200 ? "feedback.again" : "feedback.thanks"));
  }

  function shortcuts() {
    openDialog({
      title: t("cmd.shortcuts"), id: "shortcuts-dialog",
      build: () => el("table", { class: "shortcuts" }, ...shell.shortcutRows().map(([title, keys]) =>
        el("tr", {}, el("td", { textContent: title }), el("td", {}, el("kbd", { textContent: keys })))),
        el("tr", {}, el("td", { textContent: t("viewer.hint") }), el("td", {}))),
      buttons: [{ label: t("dlg.close"), primary: true, value: true }],
    });
  }

  // ---- commands and menus --------------------------------------------------------------------------------------

  const command = (id, run, extra = {}) => ({ id, title: () => t(`cmd.${id}`), run, ...extra });
  const editable = () => app.canRun();
  const commands = [
    command("openImage", openImage, { shortcut: "Ctrl+O" }),
    command("openMaterial", openMaterialDialog, { shortcut: "Ctrl+Shift+O" }),
    command("save", saveMaterial, { shortcut: "Ctrl+S", enabled: editable }),
    command("saveAs", saveMaterialAs, { shortcut: "Ctrl+Shift+S", enabled: editable }),
    command("export", () => app.exportFull(), { shortcut: "Ctrl+E", enabled: () => editable() && !state.exportFresh && !state.exporting }),
    command("exportTo", async () => { if (await chooseExportDir()) app.exportFull(); }, { enabled: editable }),
    command("openLibrary", () => reveal(state.settings.library)),
    command("preferences", preferences, { shortcut: "Ctrl+," }),
    command("resetAll", () => app.resetAll()),
    command("resetMacros", () => app.resetMacros()),
    command("copyCli", () => app.copyCli(), { enabled: editable }),
    command("modeSimple", () => app.setMode("simple"), { checked: () => state.mode === "simple" }),
    command("modeAdvanced", () => app.setMode("advanced"), { checked: () => state.mode === "advanced" }),
    command("palette", () => shell.palette(), { shortcut: "Ctrl+K", hidden: true }),
    ...PANELS.map((id) => ({ id: `panel.${id}`, title: () => t("cmd.panel", { name: t(`panel.${id}`) }),
                             run: () => togglePanel(id), checked: () => dock.has(id) })),
    ...Object.keys(PRESETS).map((name) => ({ id: `layout.${name}`, title: () => t("cmd.layout", { name: t(`layout.${name}`) }),
                                             run: () => applyLayout(PRESETS[name]()) })),
    command("layoutSave", saveLayoutAs),
    command("layoutManage", manageLayouts),
    command("layoutImport", importLayout),
    command("layoutExport", exportLayout),
    command("langPt", () => app.setLang("pt"), { checked: () => language() === "pt" }),
    command("langEn", () => app.setLang("en"), { checked: () => language() === "en" }),
    command("shortcuts", shortcuts),
    command("feedback", feedback),
    command("about", about),
  ];
  const menus = () => [
    { title: t("menu.file"), items: ["openImage", "openMaterial", "-", "save", "saveAs", "-", "export", "exportTo", "-",
                                     "openLibrary", "preferences"] },
    { title: t("menu.edit"), items: ["modeSimple", "modeAdvanced", "-", "resetMacros", "resetAll", "-", "copyCli"] },
    { title: t("menu.view"), items: [
      { title: t("menu.panels"), items: PANELS.map((id) => ({ id: `panel.${id}`, title: () => t(`panel.${id}`),
                                                              run: () => togglePanel(id), checked: () => dock.has(id) })) },
      { title: t("menu.layout"), items: [
        ...Object.keys(PRESETS).map((name) => ({ id: `layout.${name}`, title: () => t(`layout.${name}`), run: () => applyLayout(PRESETS[name]()) })),
        ...(savedLayouts.length ? ["-"] : []),
        ...savedLayouts.map((item) => ({ id: `saved.${item.name}`, title: () => item.name, run: () => useLayoutFile(item.data) })),
        "-", "layoutSave", "layoutManage", "layoutImport", "layoutExport"] },
      "-",
      { title: t("menu.language"), items: ["langPt", "langEn"] },
      "-", "palette"] },
    { title: t("menu.help"), items: ["shortcuts", "-", "feedback", "-", "about"] },
  ];
  const shell = new Shell($("menubar"), commands, menus);

  // ---- library panel and status bar ----------------------------------------------------------------------------

  const library = new LibraryPanel($("panel-library"), { onOpen: openMaterial, onReveal: reveal, onSave: saveMaterialAs });

  function refreshStatusBar() {
    $("status-library").textContent = t("status.libraryAt", { dir: state.settings.library });
    $("status-version").textContent = `${state.settings.name} ${state.settings.version}`;
  }
  $("status-library").addEventListener("click", () => reveal(state.settings.library));

  // A card dragged from the Library and dropped on the page (the preview, the maps): load that material.
  function dropMaterial(event) {
    const raw = event.dataTransfer?.getData(MATERIAL_DRAG_TYPE);
    if (!raw) return false;
    try { openMaterial(JSON.parse(raw)); } catch { return false; }
    return true;
  }

  function retitle() {
    dock.retitle();
    shell.buildBar();
    library.retitle();
    refreshStatusBar();
  }

  // Presence: the desktop program (pbrokkr) stops its server once no window has sent a heartbeat for a while, or
  // shortly after the last window says goodbye (pbrgen/server.py, Presence). A plain `serve` ignores both.
  const beat = () => fetch("/api/heartbeat", { method: "POST" }).catch(() => {});
  beat();
  setInterval(beat, 15000);
  window.addEventListener("pagehide", () => navigator.sendBeacon?.("/api/bye"));

  refreshStatusBar();
  library.refresh();
  refreshLayouts();
  if (query.get("cmd")) {
    let tries = 0;
    const timer = setInterval(() => {
      if (window.pbrgen?.done >= 1 || ++tries > 100) { clearInterval(timer); shell.run(query.get("cmd")); }
    }, 200);
  }
  return { dock, shell, library, retitle, showPanel, saveMaterial, saveMaterialAs, openMaterial, chooseExportDir,
           dropMaterial, applyLayout, refreshLayouts, checkLayout, get savedLayouts() { return savedLayouts; } };
}

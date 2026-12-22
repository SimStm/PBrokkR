// The workspace around the three steps: dock panels and layouts, the menu bar / command palette / shortcuts, the
// Library panel, and the flows that touch files (open an image or a material, save a material, choose the export
// folder, preferences). web/app.js owns the parameters and the pipeline calls and hands in what this module needs.
import { api, postJson } from "./api.js";
import { Dock } from "./dock.js";
import { confirmDialog, el, fileDialog, openDialog, promptDialog, saveMaterialDialog } from "./dialogs.js";
import { feedbackDialog } from "./feedback.js";
import { icon } from "./icons.js";
import { language, t } from "./i18n.js";
import { AREAS, HOME, PANELS, PRESETS, addPanel, checkLayout, layoutFile, loadLayout, parseLayoutFile, removePanel } from "./layout.js";
import { LibraryPanel, MATERIAL_DRAG_TYPE } from "./library.js";
import { setTheme, theme } from "./look.js";
import { preferencesDialog } from "./preferences.js";
import { Shell } from "./shell.js";
import { toast } from "./toast.js";
import { welcomeDialog, welcomeOn } from "./welcome.js";

const $ = (id) => document.getElementById(id);
const IMAGE_EXTENSIONS = [".png", ".jpg", ".jpeg", ".tga", ".tif", ".tiff", ".bmp", ".webp"];
const LAYOUT_KEY = "pbrgen.layout";    // before the areas: still read for the material area
const LAYOUTS_KEY = "pbrgen.layouts";  // { area: dock layout }
const AREA_KEY = "pbrgen.area";
const LAST_KEY = "pbrgen.last";        // the last material opened or saved: { name, target }
const PANEL_ELEMENTS = { input: "step-input", adjust: "step-adjust", export: "step-export", viewport: "viewport-wrap",
                         maps: "panel-maps", library: "panel-library", log: "panel-log" };
const folderOf = (path) => path.replace(/[\\/][^\\/]*$/, "");

function storageGet(key) { try { return localStorage.getItem(key); } catch { return null; } }
function storageSet(key, value) { try { localStorage.setItem(key, value); } catch { /* private window */ } }
function storageJson(key) { try { return JSON.parse(storageGet(key)); } catch { return null; } }

export function initWorkspace(app) {
  const { state } = app;
  let savedLayouts = [];  // [{ name, file, data }] from <library>/layouts
  let lastDir = "";       // the folder the file dialogs were last used in

  // ---- dock ----------------------------------------------------------------------------------------------------
  const panels = Object.fromEntries(PANELS.map((id) => [id, { element: $(PANEL_ELEMENTS[id]), title: () => t(`panel.${id}`) }]));
  for (const [id, panel] of Object.entries(panels)) { panel.element.classList.add("dock-panel"); panel.element.dataset.panel = id; }
  // One layout per area; the material and the selection are the same in all of them.
  const layouts = { material: storageJson(LAYOUT_KEY), ...storageJson(LAYOUTS_KEY) };
  const dock = new Dock($("dock"), panels, (layout) => {
    layouts[state.area] = layout;
    storageSet(LAYOUTS_KEY, JSON.stringify(layouts));
  });
  // URL options (screenshots, links): ?area=material|library|export, ?layout=default|classic|compare (in the material
  // area), ?show=export,library brings those panels to the front, ?cmd=<command id> runs a command once the first
  // preview is there (e.g. cmd=palette, cmd=saveAs).
  const query = new URLSearchParams(window.location.search);
  const preset = PRESETS[query.get("layout")];
  const wanted = query.get("area") || (preset || query.has("show") ? "material" : storageGet(AREA_KEY));
  state.area = AREAS.includes(wanted) ? wanted : "material";
  dock.setLayout(preset ? preset() : loadLayout(layouts[state.area], state.area));
  for (const id of (query.get("show") || "").split(",")) if (PANELS.includes(id)) dock.setLayout(addPanel(dock.layout, id));
  $("panel-source").remove();

  function showArea() {
    for (const button of $("area-switch").children) {
      const on = button.dataset.area === state.area;
      button.classList.toggle("active", on);
      button.setAttribute("aria-pressed", String(on));
    }
  }
  for (const button of $("area-switch").children) button.addEventListener("click", () => setArea(button.dataset.area));
  showArea();

  function setArea(area) {
    if (area === state.area) return;
    state.area = area;
    storageSet(AREA_KEY, area);
    dock.maximized = null;
    dock.setLayout(loadLayout(layouts[area], area));
    showArea();
  }

  const applyLayout = (layout) => dock.change(layout);
  const resetLayout = () => applyLayout(loadLayout(null, state.area));
  function showPanel(id) { dock.change(addPanel(dock.layout, id)); }
  // For an action that needs a panel: here when this area has it, else in the panel's own area.
  function revealPanel(id) {
    if (!dock.has(id)) setArea(HOME[id]);
    showPanel(id);
  }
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
      toast(name, "ok", { title: t("toast.layoutSaved"), detail: saved.file });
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
      toast(t("status.layoutImported", { name: parsed.name }), "ok");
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
      toast(name, "ok", { title: t("toast.layoutExported"), detail: path });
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
      setArea("material");
      app.showError("");
      app.setStatus(t("status.opened", { file: path }));
    } catch (error) { app.showError(error.message); }
  }

  // target: { path } (a material or preset file anywhere) or { example } (a bundled preset, read-only).
  async function openMaterial(target) {
    try {
      await app.flushDraft();  // unsaved work stays recoverable (File > Recover the draft) until something new is edited
      const result = await postJson("/api/materials/open", target);
      state.material = { name: result.name, path: result.path, example: result.example };
      // The CLI line names what was opened: a bundled preset by name, a file by its path.
      app.loadPreset(result.example && !result.path ? result.name : result.path, result.params);
      if (result.upload) app.setUpload(result.upload);
      app.markSaved();
      remember(result.name, target);
      app.renderFileInfo();
      app.showError("");
      app.setStatus(t("status.opened", { file: result.path || result.name }));
    } catch (error) { app.showError(error.message); }
  }

  const remember = (name, target) => storageSet(LAST_KEY, JSON.stringify({ name, target }));

  async function openMaterialDialog() {
    const path = await fileDialog({ mode: "open", title: t("file.openMaterial"), ext: [".json"],
                                    startDir: lastDir || `${state.settings.library}/materials` });
    if (!path) return;
    lastDir = folderOf(path);
    await openMaterial({ path });
  }

  async function writeMaterial(body, name) {
    const params = { ...state.params };
    const key = app.snapshotKey();
    try {
      const saved = await postJson("/api/materials/save", {
        ...body, params, upload_id: state.upload && state.params.input_kind !== "procedural" ? state.upload.id : null,
      });
      state.material = { name: saved.name, path: saved.path, example: false, category: body.category };
      app.renderFileInfo();
      app.showError("");
      app.markSaved(key, true);
      remember(saved.name, { path: saved.path });
      app.setStatus(t("status.saved", { file: saved.path }));
      toast(saved.name, "ok", { title: t("toast.saved"), detail: saved.path,
                                action: { label: t("prefs.openFolder"), run: () => reveal(saved.path) } });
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

  async function setLibrary(wanted) {
    state.settings = await postJson("/api/settings", { library: wanted });
    refreshStatusBar();
    app.refreshExportStep();
    await Promise.all([library.refresh(), refreshLayouts()]);
    app.setStatus(t("status.library", { dir: state.settings.library }));
  }

  const preferences = (tab) => preferencesDialog({ state, setLibrary, reveal, resetLayout, manageLayouts, reopen: preferences,
                                                   setLang: app.setLang, setMode: app.setMode }, tab);

  const welcome = () => welcomeDialog({
    last: storageJson(LAST_KEY), onImage: openImage, onProcedural: () => { app.startProcedural(); setArea("material"); },
    onOpen: async (target) => { await openMaterial(target); setArea("material"); },
    onRecover: () => shell.run("recoverDraft"), onLibrary: () => setArea("library"),
  });
  // Shown at the start of a plain visit: an address that opens something (a reload, a link, a screenshot) goes there.
  const welcomeAtStart = () => query.get("welcome") === "1"
    || (welcomeOn() && !["welcome", "upload", "preset", "cmd", "show", "layout", "area"].some((name) => query.has(name)));

  const CREATOR = { name: "Lucas Sims", links: [["sims.dev.br", "https://sims.dev.br"], ["github.com/simstm", "https://github.com/simstm"]] };

  // About, laid out like AskrGarden's: name and slogan, what it does, the name's origin, who made it, version.
  function about() {
    const link = (label, href) => el("a", { href, target: "_blank", rel: "noopener noreferrer" }, icon("external", 12), label);
    openDialog({
      title: t("about.title"), id: "about-dialog",
      build: () => el("div", { class: "about" },
        el("div", { class: "about-head" },
          el("img", { class: "about-logo", src: "brand/pbrokkr-logo.png", alt: "PBrokkR", draggable: false }),
          el("p", { class: "about-slogan", textContent: t("about.tagline") })),
        el("p", { textContent: t("about.what") }),
        el("p", { class: "muted", textContent: t("about.offline") }),
        el("section", {}, el("h4", { textContent: t("about.nameTitle") }), el("p", { textContent: t("about.name") })),
        el("section", { class: "about-creator" },
          el("h4", { textContent: t("about.creator") }), el("p", {}, el("strong", { textContent: CREATOR.name })),
          el("div", { class: "about-links" }, ...CREATOR.links.map(([label, href]) => link(label, href))),
          el("a", { class: "about-logos", href: "https://sims.dev.br", target: "_blank", rel: "noopener noreferrer", ariaLabel: "Sims.dev" },
             el("img", { class: "square", src: "brand/simsdev-new-logo-square-750.png", alt: "", draggable: false }),
             el("img", { src: "brand/simsdev-new-logo-text.png", alt: "Sims.dev", draggable: false }))),
        el("p", { class: "muted about-meta" }, `PBrokkR (pbrgen) ${state.settings.version}`, el("br"),
           `${t("about.library")}: `, el("code", { textContent: state.settings.library }), el("br"),
           el("span", { class: "small", textContent: t("about.credits") }))),
    });
  }

  async function feedback() {
    const result = await feedbackDialog({ version: state.settings.version });
    if (result?.sent) toast(t(result.status === 200 ? "feedback.again" : "feedback.thanks"), "ok");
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
    command("welcome", () => welcome(), { icon: "home" }),
    command("recoverDraft", () => app.recoverDraft().then(() => setArea("material")).catch((error) => app.showError(error.message)),
            { icon: "history", enabled: () => state.draftExists }),
    ...AREAS.map((id, index) => ({ id: `area.${id}`, title: () => t("cmd.area", { name: t(`area.${id}`) }), shortcut: String(index + 1),
                                   run: () => setArea(id), checked: () => state.area === id })),
    command("theme", () => setTheme(theme() === "light" ? "dark" : "light"), { icon: "sun" }),
    command("openImage", openImage, { shortcut: "Ctrl+O", icon: "image" }),
    command("openMaterial", openMaterialDialog, { shortcut: "Ctrl+Shift+O", icon: "folderOpen" }),
    command("save", saveMaterial, { shortcut: "Ctrl+S", enabled: editable, icon: "save" }),
    command("saveAs", saveMaterialAs, { shortcut: "Ctrl+Shift+S", enabled: editable }),
    command("export", () => app.exportFull(), { shortcut: "Ctrl+E", icon: "download",
                                                enabled: () => editable() && !state.exportFresh && !state.exporting }),
    command("exportTo", async () => { if (await chooseExportDir()) app.exportFull(); }, { enabled: editable }),
    command("openLibrary", () => reveal(state.settings.library), { icon: "library" }),
    command("preferences", () => preferences(), { shortcut: "Ctrl+,", icon: "sliders" }),
    command("resetAll", () => app.resetAll(), { icon: "reset" }),
    command("resetMacros", () => app.resetMacros()),
    command("copyCli", () => app.copyCli(), { enabled: editable, icon: "terminal" }),
    command("modeSimple", () => app.setMode("simple"), { checked: () => state.mode === "simple" }),
    command("modeAdvanced", () => app.setMode("advanced"), { checked: () => state.mode === "advanced" }),
    command("palette", () => shell.palette(), { shortcut: "Ctrl+K", hidden: true, icon: "search" }),
    ...PANELS.map((id) => ({ id: `panel.${id}`, title: () => t("cmd.panel", { name: t(`panel.${id}`) }),
                             run: () => togglePanel(id), checked: () => dock.has(id) })),
    ...Object.keys(PRESETS).map((name) => ({ id: `layout.${name}`, title: () => t("cmd.layout", { name: t(`layout.${name}`) }),
                                             run: () => applyLayout(PRESETS[name]()) })),
    command("layoutSave", saveLayoutAs),
    command("layoutManage", manageLayouts),
    command("layoutImport", importLayout),
    command("layoutExport", exportLayout),
    command("resetLayout", resetLayout, { icon: "layout" }),
    // one command that switches to the other language; its title is that language's name
    { id: "lang", title: () => (language() === "pt" ? "English" : "Português"), icon: "languages",
      run: () => app.setLang(language() === "pt" ? "en" : "pt") },
    command("shortcuts", shortcuts, { shortcut: "F1", icon: "keyboard" }),
    command("feedback", feedback, { icon: "feedback" }),
    command("about", about, { icon: "info" }),
  ];
  // Same order as AskrGarden's menus: File (open, save, export, preferences), Edit, View (panels, layouts, language),
  // Help (palette, shortcuts, feedback, about).
  const menus = () => [
    { title: t("menu.file"), items: ["welcome", "-", "openImage", "openMaterial", "recoverDraft", "-", "save", "saveAs", "-", "export", "exportTo",
                                     "copyCli", "-", "openLibrary", "preferences"] },
    { title: t("menu.edit"), items: ["modeSimple", "modeAdvanced", "-", "resetMacros", "resetAll"] },
    { title: t("menu.view"), items: [
      ...AREAS.map((id) => `area.${id}`), "-",
      { title: t("menu.panels"), items: PANELS.map((id) => ({ id: `panel.${id}`, title: () => t(`panel.${id}`),
                                                              run: () => togglePanel(id), checked: () => dock.has(id) })) },
      { title: t("menu.layout"), icon: "layout", items: [
        ...Object.keys(PRESETS).map((name) => ({ id: `layout.${name}`, title: () => t(`layout.${name}`), run: () => applyLayout(PRESETS[name]()) })),
        ...(savedLayouts.length ? ["-"] : []),
        ...savedLayouts.map((item) => ({ id: `saved.${item.name}`, title: () => item.name, run: () => useLayoutFile(item.data) })),
        "-", "layoutSave", "layoutImport", "layoutExport", "layoutManage"] },
      "resetLayout",
      "-", "theme", "lang"] },
    { title: t("menu.help"), items: ["palette", "shortcuts", "-", "feedback", "-", "about"] },
  ];
  const shell = new Shell($("menubar"), commands, menus);
  // Title bar icon buttons run their command (Open image, Open material, Save).
  for (const button of document.querySelectorAll("#topbar [data-command]")) {
    button.addEventListener("click", () => shell.run(button.dataset.command));
  }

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
  return { dock, shell, library, retitle, showPanel, revealPanel, setArea, reveal, welcome, welcomeAtStart, preferences, saveMaterial, saveMaterialAs, openMaterial, chooseExportDir,
           dropMaterial, applyLayout, refreshLayouts, checkLayout, get savedLayouts() { return savedLayouts; } };
}

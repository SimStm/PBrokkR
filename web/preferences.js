// Preferences, one tab per subject, as in every Forge app: General (language, look, adjust mode, welcome window), Library
// (the folder: change, default, open), Forge apps (the other apps found on this computer) and Panels (layouts).
// Every change applies at once; the dialog only has Close.
import { api, postJson } from "./api.js";
import { el, fileDialog, openDialog } from "./dialogs.js";
import { icon } from "./icons.js";
import { language, t } from "./i18n.js";
import { density, setDensity, setTheme, themeChoice } from "./look.js";
import { welcomeToggle } from "./welcome.js";

export const TABS = ["general", "library", "apps", "panels"];

function segmented(name, value, options, onPick) {
  const box = el("div", { class: "seg", role: "group", dataset: { pref: name } });
  for (const [id, label] of options) {
    box.append(el("button", { type: "button", class: id === value ? "active" : "", textContent: label, dataset: { value: id },
      onclick: (e) => { for (const b of box.children) b.classList.toggle("active", b === e.currentTarget); onPick(id); } }));
  }
  return box;
}
const row = (label, control) => el("div", { class: "form-row" }, el("span", { textContent: label }), control);

function libraryTab({ state, setLibrary, reveal }) {
  const path = el("code", { class: "path-box", id: "prefs-library" });
  const note = el("div", { class: "muted small" });
  const useDefault = el("button", { type: "button", class: "ghost", id: "prefs-library-default", textContent: t("prefs.useDefault"),
                                    onclick: () => change(state.settings.library_default) });
  const openFolder = el("button", { type: "button", class: "ghost", textContent: t("prefs.openFolder"),
                                    onclick: () => reveal(state.settings.library) });
  const pick = el("button", { type: "button", id: "prefs-library-change", onclick: async () => {
    const dir = await fileDialog({ mode: "folder", title: t("prefs.library"), startDir: state.settings.library });
    if (dir) await change(dir.replace(/\\/g, "/"));
  } }, icon("folderOpen", 14), el("span", { textContent: t("prefs.change") }));
  const show = () => {
    const s = state.settings;
    path.textContent = path.title = s.library;
    useDefault.disabled = s.library === s.library_default;
    openFolder.disabled = !s.library_exists;
    note.textContent = s.library_fixed ? t("prefs.libraryFixed") : "";
    note.className = "muted small";
  };
  async function change(wanted) {
    try { await setLibrary(wanted); show(); }
    catch (error) { note.textContent = error.message; note.className = "error small"; }
  }
  show();
  return el("div", { class: "block-field" },
    el("span", {}, `${t("prefs.library")}. ${t("prefs.libraryHelp")}`),
    el("div", { class: "path-row" }, path, pick, useDefault, openFolder), note,
    el("details", { class: "sub" }, el("summary", { textContent: t("prefs.treeTitle") }),
       el("pre", { class: "tree small", textContent: t("prefs.tree") })));
}

function appsTab() {
  const list = el("div", { class: "app-list", id: "prefs-apps" }, el("p", { class: "muted small", textContent: t("apps.looking") }));
  const note = el("div", { class: "small" });
  const draw = ({ apps, linked }) => list.replaceChildren(...(apps.length ? apps.map((app) => el("div", { class: "app-row", dataset: { app: app.slug } },
    el("div", { class: "grow" },
      el("b", { textContent: app.name }), app.version ? el("span", { class: "muted small", textContent: ` ${app.version}` }) : null,
      el("div", { class: "muted small", textContent: [t(`apps.kind.${app.kind}`), t(`apps.by.${app.found_by}`)].join(" · ") }),
      el("div", { class: "path small", textContent: app.root, title: app.root }),
      app.problem ? el("div", { class: "error small", textContent: app.problem }) : null),
    linked[app.slug] ? el("button", { type: "button", dataset: { unlink: app.slug }, textContent: t("apps.unlink"),
                                      onclick: () => send(() => postJson("/api/apps", { unlink: app.slug })) }) : null))
    : [el("p", { class: "muted", textContent: t("apps.none") })]));
  async function send(request) {
    note.textContent = t("apps.looking");
    note.className = "small muted";
    try { draw(await request()); note.textContent = ""; }
    catch (error) { note.textContent = error.message; note.className = "small error"; }
  }
  const link = async () => {
    const dir = await fileDialog({ mode: "folder", title: t("apps.link") });
    if (dir) await send(() => postJson("/api/apps", { link: dir }));
  };
  send(() => api("/api/apps"));
  return el("div", { class: "block-field" }, el("p", { textContent: t("apps.help") }), list, note,
    el("div", { class: "path-row" },
      el("button", { type: "button", id: "prefs-app-link", onclick: link }, icon("folderOpen", 14), el("span", { textContent: t("apps.link") })),
      el("button", { type: "button", class: "ghost", id: "prefs-app-probe", textContent: t("apps.probe"), onclick: () => send(() => api("/api/apps?probe=1")) })));
}

// host: { state, setLibrary(dir), reveal(path), setLang, setMode, resetLayout, manageLayouts, reopen(tab) }
export function preferencesDialog(host, start = "general") {
  const { state } = host;
  const build = {
    general: () => el("div", {},
      row(t("prefs.language"), segmented("lang", language(), [["pt", "Português"], ["en", "English"]],
        (lang) => { host.setLang(lang); document.getElementById("prefs-dialog")?.querySelector(".dlg-x").click(); host.reopen("general"); })),
      row(t("prefs.theme"), segmented("theme", themeChoice(), ["dark", "light", "system"].map((id) => [id, t(`theme.${id}`)]), setTheme)),
      row(t("prefs.density"), segmented("density", density(), ["normal", "compact"].map((id) => [id, t(`density.${id}`)]), setDensity)),
      row(t("prefs.mode"), segmented("mode", state.mode, [["simple", t("top.simple")], ["advanced", t("top.advanced")]], host.setMode)),
      row(t("welcome.title"), welcomeToggle())),
    library: () => libraryTab(host),
    apps: () => appsTab(),
    panels: () => el("div", {},
      el("p", { textContent: t("prefs.panelsHelp") }),
      el("div", { class: "path-row" },
        el("button", { type: "button", id: "prefs-reset-layout", textContent: t("cmd.resetLayout"), onclick: host.resetLayout }),
        el("button", { type: "button", class: "ghost", id: "prefs-layouts", textContent: t("cmd.layoutManage"), onclick: host.manageLayouts }))),
  };
  return openDialog({
    title: t("prefs.title"), id: "prefs-dialog", wide: true,
    build: () => {
      const page = el("div", { class: "tab-page", role: "tabpanel" });
      const tabs = el("div", { class: "tabs-list", role: "tablist" }, ...TABS.map((id) => el("button", { type: "button", role: "tab",
        dataset: { tab: id }, textContent: t(`prefs.tab.${id}`), onclick: () => show(id) })));
      const show = (id) => {
        for (const tab of tabs.children) {
          tab.classList.toggle("active", tab.dataset.tab === id);
          tab.setAttribute("aria-selected", String(tab.dataset.tab === id));
        }
        page.replaceChildren(build[id]());
      };
      show(start);
      return el("div", { class: "prefs" }, tabs, page);
    },
    buttons: [{ label: t("prefs.saved"), note: true }, { label: t("dlg.close"), primary: true, id: "prefs-close", value: true }],
  });
}

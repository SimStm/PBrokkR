// Dialogs: a small modal helper, the app's own file dialog (open / save / choose a folder anywhere on this computer,
// over GET /api/browse) and the "save material" dialog that asks the name and the category.
// The browser's own file picker cannot return a real path, and the server needs one to write files where the user
// wants them; so the dialog is ours and the server lists the folders.
import { api } from "./api.js";
import { t } from "./i18n.js";

export function el(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(props)) {
    if (key === "class") node.className = value;
    else if (key === "dataset") Object.assign(node.dataset, value);
    else if (key.startsWith("on")) node.addEventListener(key.slice(2), value);
    else if (value !== undefined && value !== null && value !== false) node[key] = value;
  }
  node.append(...children.filter((child) => child !== null && child !== undefined && child !== false));
  return node;
}

// Opens a modal. `build(close)` returns the body element; buttons are [{ label, primary, value | run }] where run()
// returns the dialog's result (or undefined to stay open). Resolves with the result, or null when cancelled.
export function openDialog({ title, id, wide, build, buttons = [] }) {
  return new Promise((resolve) => {
    const dialog = el("dialog", { class: `dlg${wide ? " wide" : ""}` });
    if (id) dialog.id = id;
    let result = null;
    let done = false;
    // Called by the buttons and by the "close" event (Esc): the event alone can be lost when the page is re-drawn in
    // the same task, and the promise would then never resolve.
    const finish = () => { if (done) return; done = true; dialog.remove(); resolve(result); };
    const close = (value) => { result = value ?? null; if (dialog.open) dialog.close(); finish(); };
    const foot = el("div", { class: "dlg-foot" });
    for (const button of buttons) {
      if (button.note) { foot.append(el("span", { class: "muted small dlg-note", textContent: button.label })); continue; }
      const node = el("button", { type: "button", class: button.primary ? "primary" : "", textContent: button.label });
      if (button.id) node.id = button.id;
      node.addEventListener("click", async () => {
        const value = button.run ? await button.run() : button.value;
        if (value !== undefined) close(value);
      });
      foot.append(node);
    }
    dialog.append(
      el("div", { class: "dlg-head" }, el("b", { textContent: title }),
         el("button", { type: "button", class: "dlg-x", textContent: "×", title: t("dlg.close"), onclick: () => close(null) })),
      el("div", { class: "dlg-body" }, build(close)), ...(buttons.length ? [foot] : []));
    dialog.addEventListener("close", finish);
    dialog.addEventListener("keydown", (event) => {
      if (event.key === "Enter" && event.target.tagName === "INPUT" && !event.target.dataset.noSubmit) {
        const primary = foot.querySelector("button.primary:not(:disabled)");
        if (primary) { event.preventDefault(); primary.click(); }
      }
    });
    document.body.append(dialog);
    dialog.showModal();
  });
}

export function confirmDialog(title, text, yes) {
  return openDialog({ title, build: () => el("p", { textContent: text }),
                      buttons: [{ label: t("dlg.cancel"), value: null }, { label: yes, primary: true, value: true }] });
}

export function promptDialog(title, label, value = "") {
  let input;
  return openDialog({
    title,
    build: () => el("label", { class: "field" }, el("span", { class: "label", textContent: label }),
                    input = el("input", { type: "text", value, spellcheck: false, autofocus: true })),
    buttons: [{ label: t("dlg.cancel"), value: null },
              { label: t("dlg.ok"), primary: true, run: () => input.value.trim() || undefined }],
  });
}

const PLACE_ICONS = { library: "▣", documents: "▤", desktop: "▭", downloads: "⇩", pictures: "◩", home: "⌂",
                      examples: "★", drive: "⛁" };
const joinPath = (dir, name) => `${dir.replace(/\/+$/, "")}/${name}`;

function formatBytes(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(0)} KB`;
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
}

// mode "open": pick an existing file ending in `ext`; "save": a folder and a file name (ext[0] is appended when
// missing; an existing file asks before replacing); "folder": pick a folder (it may be typed and not exist yet).
// Resolves with the full path (forward slashes) or null.
export function fileDialog({ mode = "open", title, ext = [], startDir = "", name = "" }) {
  let listing = null;
  let selected = null;
  let pathInput, list, nameInput, places, note;
  const accept = () => document.getElementById("file-accept");  // built by openDialog after the body
  const exts = ext.map((e) => e.toLowerCase());

  async function go(dir) {
    try {
      listing = await api(`/api/browse?dir=${encodeURIComponent(dir)}&ext=${encodeURIComponent(exts.join(","))}`);
    } catch (error) {
      note.textContent = error.message;
      return;
    }
    selected = null;
    // A typed folder that does not exist yet: in save / folder mode it is kept and created on save.
    const wanted = mode !== "open" && listing.missing ? listing.missing : listing.dir;
    pathInput.value = wanted;
    note.textContent = mode !== "open" && listing.missing ? t("file.willCreate") : "";
    places.replaceChildren(...listing.places.map((place) => el("button", {
      type: "button", class: `place${place.path === listing.dir ? " active" : ""}`, title: place.path,
      onclick: () => go(place.path),
    }, el("span", { class: "icon", textContent: PLACE_ICONS[place.id] || "▢" }),
       el("span", { textContent: place.label || t(`file.place.${place.id}`) }))));
    const rows = [];
    if (listing.parent) rows.push(el("div", { class: "row-item folder up", ondblclick: () => go(listing.parent), onclick: () => go(listing.parent) },
                                     el("span", { class: "icon", textContent: "↰" }), el("span", { textContent: ".." })));
    for (const folder of listing.dirs) {
      rows.push(el("div", { class: "row-item folder", dataset: { name: folder }, ondblclick: () => go(joinPath(listing.dir, folder)),
                            onclick: (event) => select(event.currentTarget, null) },
                   el("span", { class: "icon", textContent: "▸" }), el("span", { textContent: folder })));
    }
    for (const file of listing.files) {
      rows.push(el("div", { class: "row-item file", dataset: { name: file.name },
                            onclick: (event) => select(event.currentTarget, file.name),
                            ondblclick: () => { select(null, file.name); accept().click(); } },
                   el("span", { class: "icon", textContent: "▫" }), el("span", { class: "grow", textContent: file.name }),
                   el("span", { class: "muted small", textContent: formatBytes(file.bytes) })));
    }
    if (!listing.dirs.length && !listing.files.length) rows.push(el("div", { class: "muted small pad", textContent: t("file.empty") }));
    list.replaceChildren(...rows);
    refresh();
  }

  function select(row, fileName) {
    for (const item of list.querySelectorAll(".selected")) item.classList.remove("selected");
    row?.classList.add("selected");
    selected = fileName;
    if (fileName && nameInput) nameInput.value = fileName;
    refresh();
  }

  function refresh() {
    if (!accept()) return;
    if (mode === "open") accept().disabled = !selected;
    else if (mode === "save") accept().disabled = !nameInput.value.trim();
  }

  function fileName() {
    let value = nameInput.value.trim().replace(/[\\/:*?"<>|]/g, "");
    if (value && exts.length && !exts.some((e) => value.toLowerCase().endsWith(e))) value += exts[0];
    return value;
  }

  return openDialog({
    title, id: "file-dialog", wide: true,
    build: () => {
      pathInput = el("input", { type: "text", class: "path", spellcheck: false, dataset: { noSubmit: "1" },
                                onkeydown: (event) => { if (event.key === "Enter") go(pathInput.value.trim()); } });
      list = el("div", { class: "file-list" });
      places = el("div", { class: "places" });
      note = el("div", { class: "muted small file-note" });
      const body = el("div", { class: "file-dialog" },
        el("div", { class: "path-bar" },
           el("button", { type: "button", textContent: "↰", title: t("file.up"), onclick: () => listing?.parent && go(listing.parent) }),
           pathInput, el("button", { type: "button", textContent: t("file.go"), onclick: () => go(pathInput.value.trim()) })),
        el("div", { class: "file-main" }, places, list), note);
      if (mode === "save") {
        nameInput = el("input", { type: "text", value: name, spellcheck: false, oninput: refresh });
        body.append(el("label", { class: "field" }, el("span", { class: "label", textContent: t("file.name") }), nameInput));
      }
      queueMicrotask(() => go(startDir));
      return body;
    },
    buttons: [
      { label: t("dlg.cancel"), value: null },
      { label: t(mode === "open" ? "file.open" : mode === "save" ? "file.save" : "file.choose"), primary: true, id: "file-accept",
        run: async () => {
          const dir = pathInput.value.trim().replace(/\\/g, "/");
          if (mode === "folder") return dir || undefined;
          if (mode === "open") return selected ? joinPath(listing.dir, selected) : undefined;
          const file = fileName();
          if (!file) return undefined;
          if (listing.files.some((f) => f.name.toLowerCase() === file.toLowerCase()) && dir === listing.dir
              && !await confirmDialog(t("file.replaceTitle"), t("file.replace", { name: file }), t("file.replaceYes"))) {
            return undefined;
          }
          return joinPath(dir, file);
        } },
    ],
  });
}

// "Save material": the name, the category (free typing with suggestions: the library's own folders first, then the
// usual ones) and where it will land. Resolves { category, name, overwrite } | { elsewhere: true, name } | null.
export function saveMaterialDialog({ library, name = "", category = "" }) {
  let nameInput, categoryInput, where, warn;
  const existing = (cat) => (library.categories.find((c) => c.name.toLowerCase() === cat.toLowerCase())?.materials || [])
    .map((m) => m.name.toLowerCase());
  const own = library.categories.map((c) => c.name).filter(Boolean);
  const options = [...own, ...library.suggestions.filter((s) => !own.some((o) => o.toLowerCase() === s))];
  const clash = () => existing(categoryInput.value.trim()).includes(nameInput.value.trim().toLowerCase());
  function refresh() {
    const cat = categoryInput.value.trim();
    const file = nameInput.value.trim() || "…";
    where.textContent = `${library.root}/materials/${cat ? `${cat}/` : ""}${file}.json`;
    warn.hidden = !clash();
    for (const chip of document.querySelectorAll("#save-dialog .cat-chip")) chip.classList.toggle("active", chip.textContent === cat);
  }
  return openDialog({
    title: t("save.title"), id: "save-dialog",
    build: () => {
      nameInput = el("input", { type: "text", id: "save-name", value: name, spellcheck: false, oninput: refresh });
      categoryInput = el("input", { type: "text", id: "save-category", value: category, spellcheck: false, oninput: refresh,
                                    placeholder: t("save.categoryPlaceholder") });
      categoryInput.setAttribute("list", "save-categories");
      where = el("div", { class: "path small" });
      warn = el("div", { class: "warn small", textContent: t("save.exists"), hidden: true });
      const chips = el("div", { class: "cat-chips" }, ...options.map((option) => el("button", {
        type: "button", class: `cat-chip${own.includes(option) ? " own" : ""}`, textContent: option,
        onclick: () => { categoryInput.value = option; refresh(); },
      })));
      queueMicrotask(() => { refresh(); nameInput.focus(); nameInput.select(); });
      return el("div", { class: "form" },
        el("label", { class: "field" }, el("span", { class: "label", textContent: t("save.name") }), nameInput),
        el("label", { class: "field" }, el("span", { class: "label", textContent: t("save.category") }), categoryInput),
        el("datalist", { id: "save-categories" }, ...options.map((option) => el("option", { value: option }))),
        el("div", { class: "muted small", textContent: t("save.categoryHelp") }), chips,
        el("div", { class: "label", textContent: t("save.where") }), where, warn,
        el("div", { class: "muted small", textContent: t("save.keeps") }));
    },
    buttons: [
      { label: t("save.elsewhere"), id: "save-elsewhere", run: () => ({ elsewhere: true, name: nameInput.value.trim() }) },
      { label: t("dlg.cancel"), value: null },
      { label: t("save.go"), primary: true, id: "save-go",
        run: () => (nameInput.value.trim()
          ? { category: categoryInput.value.trim(), name: nameInput.value.trim(), overwrite: clash() } : undefined) },
    ],
  });
}

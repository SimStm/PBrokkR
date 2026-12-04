// The Library panel: the user's saved materials by category (folders of <library>/materials/) and the bundled
// examples (read-only). Thumbnails come from the server (GET /api/thumb), never from the browser's own render.
// A card opens on click, and can be dragged onto the 3D preview or the maps: it loads where it is dropped.
import { api } from "./api.js";
import { el } from "./dialogs.js";
import { t } from "./i18n.js";

export const MATERIAL_DRAG_TYPE = "application/x-pbrgen-material";
const fold = (text) => text.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();

export class LibraryPanel {
  // callbacks: onOpen({ path } | { example }), onReveal(path), onSave()
  constructor(container, callbacks) {
    this.container = container;
    this.callbacks = callbacks;
    this.listing = null;
    this.query = "";
    this.search = el("input", { type: "search", spellcheck: false, oninput: () => { this.query = this.search.value; this.draw(); } });
    this.body = el("div", { class: "lib-body" });
    this.saveButton = el("button", { type: "button", id: "library-save", onclick: () => callbacks.onSave() });
    this.folderButton = el("button", { type: "button", id: "library-folder", onclick: () => this.listing && callbacks.onReveal(this.listing.root) });
    this.refreshButton = el("button", { type: "button", textContent: "↻", onclick: () => this.refresh() });
    container.append(el("div", { class: "lib-bar" }, this.search, this.saveButton, this.folderButton, this.refreshButton), this.body);
    this.retitle();
  }

  retitle() {
    this.search.placeholder = t("lib.search");
    this.saveButton.textContent = t("lib.save");
    this.folderButton.textContent = t("lib.folder");
    this.folderButton.title = this.listing ? this.listing.root : "";
    this.refreshButton.title = t("lib.refresh");
    if (this.listing) this.draw();
  }

  async refresh() {
    try {
      this.listing = await api("/api/library");
      this.folderButton.title = this.listing.root;
      this.draw();
    } catch (error) {
      this.body.replaceChildren(el("div", { class: "error small", textContent: error.message }));
    }
  }

  card(name, target, thumbUrl, stamp) {
    const image = el("img", { alt: "", loading: "lazy", draggable: false, src: `${thumbUrl}${stamp ? `&v=${stamp}` : ""}` });
    image.addEventListener("error", () => { image.replaceWith(el("div", { class: "lib-blank", textContent: name.slice(0, 2).toUpperCase() })); });
    const card = el("button", { type: "button", class: "lib-card", title: target.path || name, draggable: true,
                                dataset: target.example ? { example: target.example } : { path: target.path },
                                onclick: () => this.callbacks.onOpen(target) },
      image, el("span", { class: "lib-name", textContent: name }));
    card.addEventListener("dragstart", (event) => {
      event.dataTransfer.setData(MATERIAL_DRAG_TYPE, JSON.stringify(target));
      event.dataTransfer.effectAllowed = "copy";
    });
    return card;
  }

  section(title, cards, note) {
    return el("section", { class: "lib-section" },
      el("h4", {}, el("span", { textContent: title }), note ? el("span", { class: "muted small", textContent: ` ${note}` }) : null),
      el("div", { class: "lib-grid" }, ...cards));
  }

  draw() {
    const listing = this.listing;
    const query = fold(this.query.trim());
    const keep = (name) => !query || fold(name).includes(query);
    const sections = [];
    for (const category of listing.categories) {
      const cards = category.materials.filter((m) => keep(m.name) || keep(category.name)).map((m) =>
        this.card(m.name, { path: m.path }, `/api/thumb?path=${encodeURIComponent(m.path)}`, Math.round(m.modified)));
      if (cards.length) sections.push(this.section(category.name || t("lib.uncategorized"), cards));
    }
    if (!listing.categories.length && !query) {
      sections.push(el("div", { class: "muted small pad", textContent: t("lib.empty", { dir: `${listing.root}/materials` }) }));
    }
    const examples = listing.examples.filter(keep).map((name) =>
      this.card(name, { example: name }, `/api/thumb?example=${encodeURIComponent(name)}`));
    if (examples.length) sections.push(this.section(t("lib.examples"), examples, t("lib.readOnly")));
    this.body.replaceChildren(...sections);
  }
}

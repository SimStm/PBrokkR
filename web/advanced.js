// Advanced mode: one control per parameter, grouped as in pbrgen/params.py GROUPS, each with a help expander
// (what it does, which maps it affects, typical range, tip, default) built from /api/params.
import { language, t } from "./i18n.js";

const PREFIX = /^(input|seam|photo|height|normal|ao|curvature|cavity|roughness|mask|pack|proc|tone|slope|export|texpack)_/;
// Groups open by default for each input kind; Photo is hidden unless the input is a photo, Procedural unless it is
// procedural (which has no input and no seam pass).
const OPEN_BY_KIND = {
  photo: ["Input", "Photo", "Height", "Normal"],
  height: ["Input", "Seam", "Height", "Normal"],
  normal: ["Input", "Height", "Normal"],
  procedural: ["Procedural", "Height", "Normal"],
};

const sameValue = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const fold = (text) => text.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();

function formatValue(value) {
  if (Array.isArray(value)) return value.join(", ");
  if (typeof value === "boolean") return value ? "true" : "false";
  return String(value);
}

export class AdvancedPanel {
  // callbacks: onChange(key, value), onReset(key), onResetGroup(keys), onError(message)
  constructor(container, schema, callbacks) {
    this.container = container;
    this.schema = schema;
    this.callbacks = callbacks;
    this.kind = "height";
    this.open = new Set(OPEN_BY_KIND.height);
    this.helpOpen = new Set();
    this.controls = {};  // key -> {element, set, help}
    this.groups = {};    // group -> {details, keys, changed}
    this.query = "";
    this.keySet = null;
  }

  build() {
    this.container.replaceChildren();
    this.controls = {};
    this.groups = {};
    const byGroup = {};
    for (const [key, info] of Object.entries(this.schema)) (byGroup[info.group] ||= []).push(key);
    for (const [group, keys] of Object.entries(byGroup)) {
      const details = document.createElement("details");
      details.className = "group";
      details.dataset.group = group;
      const summary = document.createElement("summary");
      summary.innerHTML = `<span>${t(`group.${group}`)}</span><span class="count">${keys.length}</span>` +
        `<span class="changed-count"></span>`;
      const reset = document.createElement("button");
      reset.type = "button";
      reset.className = "link";
      reset.textContent = t("adv.resetGroup");
      reset.addEventListener("click", (event) => { event.preventDefault(); this.callbacks.onResetGroup(keys); });
      summary.append(reset);
      details.append(summary);
      const body = document.createElement("div");
      body.className = "group-body";
      for (const key of keys) {
        const control = this.makeControl(key, this.schema[key]);
        this.controls[key] = control;
        body.append(control.element);
      }
      details.append(body);
      details.addEventListener("toggle", () => {
        if (this.filtering()) return;  // a search opens groups temporarily
        if (details.open) this.open.add(group); else this.open.delete(group);
      });
      this.groups[group] = { details, keys, changedLabel: summary.querySelector(".changed-count"), reset };
      this.container.append(details);
    }
    this.applyVisibility();
  }

  makeControl(key, info) {
    const wrap = document.createElement("div");
    wrap.className = "control";
    wrap.dataset.key = key;
    const head = document.createElement("div");
    head.className = "head";
    const name = document.createElement("span");
    name.className = "name";
    name.textContent = key.replace(PREFIX, "");
    name.title = key;
    const badge = document.createElement("span");
    badge.className = "badge";
    badge.textContent = t("adv.macro");
    badge.hidden = true;
    const helpButton = document.createElement("button");
    helpButton.type = "button";
    helpButton.className = "help-btn";
    helpButton.textContent = "?";
    helpButton.title = t("adv.help");
    const reset = document.createElement("button");
    reset.type = "button";
    reset.className = "reset";
    reset.textContent = t("adv.reset");
    reset.title = `${t("adv.default")}: ${formatValue(info.default)}`;
    head.append(name, badge, helpButton, reset);
    const editor = document.createElement("div");
    editor.className = "editor";
    const help = this.makeHelp(key, info);
    help.hidden = !this.helpOpen.has(key);
    helpButton.classList.toggle("open", !help.hidden);
    wrap.append(head, editor, help);

    helpButton.addEventListener("click", () => this.toggleHelp(key));
    reset.addEventListener("click", () => this.callbacks.onReset(key));

    let set;
    const commit = (value) => this.callbacks.onChange(key, value);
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
      text.placeholder = t("adv.listPlaceholder");
      text.addEventListener("change", () => {
        const values = text.value.split(",").map((s) => s.trim()).filter(Boolean).map(Number);
        if (values.some(Number.isNaN)) { this.callbacks.onError(t("error.numbers", { key })); return; }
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
    return { element: wrap, set, help, helpButton, badge };
  }

  makeHelp(key, info) {
    const lang = language();
    const help = document.createElement("div");
    help.className = "help";
    const text = document.createElement("p");
    text.textContent = info[`help_${lang}`] || info.doc;
    const list = document.createElement("dl");
    const row = (label, content) => {
      const dt = document.createElement("dt");
      dt.textContent = label;
      const dd = document.createElement("dd");
      if (content instanceof Node) dd.append(content); else dd.textContent = content;
      list.append(dt, dd);
    };
    const chips = document.createElement("span");
    chips.className = "chips";
    for (const map of info.affects || []) {
      const chip = document.createElement("span");
      chip.className = "chip";
      chip.textContent = t(`map.${map}`);
      chips.append(chip);
    }
    row(t("adv.affects"), chips);
    if (info.range) row(t("adv.range"), `${info.range[0]} – ${info.range[1]}`);
    else if (info.choices) row(t("adv.range"), info.choices.join(" · "));
    row(t("adv.tip"), info[`tip_${lang}`] || "");
    const code = document.createElement("code");
    code.textContent = formatValue(info.default);
    row(t("adv.default"), code);
    help.append(text, list);
    return help;
  }

  toggleHelp(key, open) {
    const control = this.controls[key];
    if (!control) return;
    const show = open ?? control.help.hidden;
    control.help.hidden = !show;
    control.helpButton.classList.toggle("open", show);
    if (show) this.helpOpen.add(key); else this.helpOpen.delete(key);
  }

  // Opens a parameter's help and scrolls it into view (also used by ?help=<key>).
  openHelp(key) {
    const control = this.controls[key];
    if (!control) return;
    const details = control.element.closest("details");
    details.open = true;
    this.open.add(details.dataset.group);
    this.toggleHelp(key, true);
    control.element.scrollIntoView({ block: "center" });
  }

  // params: effective values; macroMoved: keys a macro changed.
  refresh(params, macroMoved) {
    for (const [key, control] of Object.entries(this.controls)) {
      control.set(params[key]);
      control.element.classList.toggle("changed", !sameValue(params[key], this.schema[key].default));
      control.badge.hidden = !macroMoved.has(key);
    }
    for (const group of Object.values(this.groups)) {
      const changed = group.keys.filter((key) => !sameValue(params[key], this.schema[key].default)).length;
      group.changedLabel.textContent = changed ? `· ${t("adv.changed", { n: changed })}` : "";
      group.reset.hidden = !changed;
    }
  }

  setKind(kind) {
    if (kind === this.kind) return;
    this.kind = kind;
    this.open = new Set(OPEN_BY_KIND[kind] || OPEN_BY_KIND.height);
    this.applyVisibility();
  }

  relevant(key) {
    const info = this.schema[key];
    if (info.group === "Photo") return this.kind === "photo";
    if (info.group === "Procedural") return this.kind === "procedural";
    if (info.group === "Seam" || (key.startsWith("input_") && key !== "input_kind")) {
      return this.kind !== "procedural" && this.relevantInput(key);
    }
    return true;
  }

  relevantInput(key) {
    if (key === "input_normal_convention") return this.kind === "normal";
    if (key === "input_channel") return this.kind !== "normal";
    return true;
  }

  filtering() { return Boolean(this.query) || Boolean(this.keySet); }

  // query: free text (key, help in the current language, group name); keySet: only these keys (macro filter).
  filter(query, keySet = null) {
    this.query = fold(query.trim());
    this.keySet = keySet;
    return this.applyVisibility();
  }

  applyVisibility() {
    const lang = language();
    let total = 0;
    for (const [group, entry] of Object.entries(this.groups)) {
      let visible = 0;
      for (const key of entry.keys) {
        const info = this.schema[key];
        // Both languages: a Portuguese user may still search an English term from a tutorial.
        const haystack = fold(`${key} ${info[`help_${lang}`] || ""} ${info.help_en || ""} ${info.help_pt || ""} ` +
                              `${t(`group.${group}`)}`);
        // A macro filter shows what the macro moved even if the input kind hides it normally.
        const show = this.keySet ? this.keySet.has(key)
          : this.relevant(key) && (!this.query || haystack.includes(this.query));
        this.controls[key].element.hidden = !show;
        visible += show ? 1 : 0;
      }
      entry.details.hidden = visible === 0;
      entry.details.open = this.filtering() ? visible > 0 : this.open.has(group);
      total += visible;
    }
    return total;
  }

  flash(keys) {
    for (const key of keys) {
      const element = this.controls[key]?.element;
      if (!element) continue;
      element.classList.remove("flash");
      void element.offsetWidth;  // restart the animation
      element.classList.add("flash");
    }
  }
}

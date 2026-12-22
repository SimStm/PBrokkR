// The desktop-like shell: one list of commands that feeds the menu bar, the command palette (Ctrl+K) and the
// keyboard shortcuts. A command is { id, title: () => string, shortcut?, run, enabled?: () => bool,
// checked?: () => bool }; menus are [{ title, items: [command id | "-" | { title, items }] }].
import { el } from "./dialogs.js";
import { t } from "./i18n.js";
import { icon } from "./icons.js";

// The left column of a menu row: a check mark when the command is on, else its icon, else an empty gap.
function gutter(checked, name) {
  if (checked) return icon("check", 14);
  return name ? icon(name, 14) : el("span", { class: "menu-gap" });
}

const MAC = /Mac|iPhone|iPad/.test(navigator.platform);
const fold = (text) => text.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();

// "Ctrl+Shift+S" as shown in a menu: Cmd on macOS.
export function shortcutLabel(shortcut) {
  return MAC ? shortcut.replace("Ctrl", "⌘").replace("Shift", "⇧").replace("Alt", "⌥").replaceAll("+", "") : shortcut;
}

function matches(event, shortcut) {
  const parts = shortcut.split("+");
  const key = parts.pop();
  const ctrl = parts.includes("Ctrl");
  if (ctrl !== (MAC ? event.metaKey : event.ctrlKey) || parts.includes("Shift") !== event.shiftKey
      || parts.includes("Alt") !== event.altKey) return false;
  return event.key.toLowerCase() === key.toLowerCase() || (key === "," && event.key === ",");
}

// A one-key shortcut (1, 2, 3) belongs to the field being typed in.
const typing = (target) => Boolean(target?.closest?.("textarea, select, [contenteditable], "
  + "input:not([type=range], [type=checkbox], [type=radio], [type=button])"));

export class Shell {
  constructor(menuBar, commands, menus) {
    this.menuBar = menuBar;
    this.commands = new Map(commands.map((command) => [command.id, command]));
    this.menus = menus;  // a function: menus are rebuilt each time one opens (saved layouts, panels shown)
    this.open = null;    // the open top-level menu's popup
    this.buildBar();
    document.addEventListener("keydown", (event) => this.onKey(event));
    document.addEventListener("pointerdown", (event) => {
      if (this.open && !event.target.closest(".menu-popup, .menu-button")) this.closeMenu();
    });
  }

  run(id) {
    const command = this.commands.get(id);
    if (command && (!command.enabled || command.enabled())) command.run();
  }

  buildBar() {
    this.menuBar.replaceChildren(...this.menus().map((menu, index) => el("button", {
      type: "button", class: "menu-button", textContent: menu.title, dataset: { menu: String(index) },
      onclick: (event) => (this.open?.dataset.menu === String(index) ? this.closeMenu() : this.openMenu(index, event.currentTarget)),
      onpointerenter: (event) => { if (this.open && this.open.dataset.menu !== String(index)) this.openMenu(index, event.currentTarget); },
    })));
  }

  closeMenu() {
    this.open?.remove();
    this.open = null;
    for (const button of this.menuBar.children) button.classList.remove("open");
  }

  openMenu(index, button) {
    this.closeMenu();
    const popup = this.popup(this.menus()[index].items);
    popup.dataset.menu = String(index);
    const rect = button.getBoundingClientRect();
    Object.assign(popup.style, { left: `${rect.left}px`, top: `${rect.bottom}px` });
    document.body.append(popup);
    button.classList.add("open");
    this.open = popup;
  }

  popup(items) {
    const popup = el("div", { class: "menu-popup" });
    for (const item of items) {
      if (item === "-") { popup.append(el("div", { class: "menu-sep" })); continue; }
      if (typeof item === "object" && item.items) {
        const row = el("div", { class: "menu-item sub" }, gutter(null, item.icon),
                       el("span", { class: "grow", textContent: item.title }), icon("chevron", 13));
        row.addEventListener("pointerenter", () => {
          for (const other of popup.querySelectorAll(":scope > .menu-popup")) other.remove();
          const child = this.popup(item.items);
          child.classList.add("child");
          child.style.top = `${row.offsetTop - 4}px`;
          popup.append(child);
        });
        popup.append(row);
        continue;
      }
      const command = typeof item === "string" ? this.commands.get(item) : item;
      if (!command) continue;
      const enabled = !command.enabled || command.enabled();
      const row = el("button", { type: "button", class: "menu-item", disabled: !enabled, dataset: { command: command.id || "" } },
        gutter(command.checked?.(), command.icon),
        el("span", { class: "grow", textContent: command.title() }),
        command.shortcut ? el("kbd", { textContent: shortcutLabel(command.shortcut) }) : null);
      row.addEventListener("pointerenter", () => { for (const other of popup.querySelectorAll(":scope > .menu-popup")) other.remove(); });
      row.addEventListener("click", () => { this.closeMenu(); command.run(); });
      popup.append(row);
    }
    return popup;
  }

  onKey(event) {
    if (event.key === "Escape" && this.open) { this.closeMenu(); return; }
    if (document.querySelector("dialog[open]") && !(event.key.toLowerCase() === "k" && (event.ctrlKey || event.metaKey))) return;
    for (const command of this.commands.values()) {
      if (!command.shortcut || !matches(event, command.shortcut)) continue;
      if (command.shortcut.length === 1 && typing(event.target)) return;
      event.preventDefault();
      if (!command.enabled || command.enabled()) command.run();
      return;
    }
  }

  // The command palette: type to filter (accents ignored), arrows to move, Enter to run.
  palette() {
    if (document.getElementById("palette")) return;
    const dialog = el("dialog", { id: "palette", class: "palette" });
    const input = el("input", { type: "search", spellcheck: false, placeholder: t("palette.placeholder") });
    const list = el("div", { class: "palette-list" });
    let rows = [];
    let active = 0;
    // Removed here, not only on the "close" event: that event is queued, and it can be lost when the command re-draws
    // the dock in the same task (seen in headless Edge), which left a closed palette in the page.
    const shut = () => { if (dialog.open) dialog.close(); dialog.remove(); };
    const draw = () => {
      const query = fold(input.value.trim());
      const found = [...this.commands.values()].filter((c) => !c.hidden && (!query || fold(c.title()).includes(query)));
      active = Math.min(active, Math.max(0, found.length - 1));
      rows = found.map((command, index) => {
        const enabled = !command.enabled || command.enabled();
        const row = el("button", { type: "button", class: `palette-item${index === active ? " active" : ""}`, disabled: !enabled,
                                   dataset: { command: command.id } },
          gutter(command.checked?.(), command.icon),
          el("span", { class: "grow", textContent: command.title() }),
          command.shortcut ? el("kbd", { textContent: shortcutLabel(command.shortcut) }) : null);
        row.addEventListener("click", () => { shut(); command.run(); });
        return row;
      });
      list.replaceChildren(...(rows.length ? rows : [el("div", { class: "muted small pad", textContent: t("palette.none") })]));
    };
    input.addEventListener("input", () => { active = 0; draw(); });
    input.addEventListener("keydown", (event) => {
      if (event.key === "ArrowDown" || event.key === "ArrowUp") {
        event.preventDefault();
        active = (active + (event.key === "ArrowDown" ? 1 : -1) + rows.length) % Math.max(1, rows.length);
        draw();
        list.querySelector(".active")?.scrollIntoView({ block: "nearest" });
      } else if (event.key === "Enter") {
        event.preventDefault();
        list.querySelector(".active:not(:disabled)")?.click();
      }
    });
    dialog.append(el("div", { class: "palette-input" }, icon("search", 15), input), list);
    dialog.addEventListener("close", () => dialog.remove());
    dialog.addEventListener("click", (event) => { if (event.target === dialog) shut(); });
    document.body.append(dialog);
    dialog.showModal();
    draw();
  }

  // Help > Keyboard shortcuts: every command that has one.
  shortcutRows() {
    return [...this.commands.values()].filter((c) => c.shortcut).map((c) => [c.title(), shortcutLabel(c.shortcut)]);
  }
}

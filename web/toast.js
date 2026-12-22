// Notices at the bottom right, as in every Forge app: info (blue), ok (green), warn (amber), error (red), with an
// optional title, detail line and action button. They leave by themselves (paused while hovered); at most four.
// The page's current error is one more card (#error, showError in web/app.js): it stays until the error is gone.
import { el } from "./dialogs.js";
import { icon } from "./icons.js";
import { t } from "./i18n.js";

const SECONDS = { info: 5, ok: 5, warn: 7, error: 10 };
const ICONS = { info: "info", ok: "check", warn: "alert", error: "alert" };
const box = () => document.getElementById("toasts");

export function toast(text, kind = "info", { title, detail, action } = {}) {
  const card = el("div", { class: `toast ${kind}`, role: "status", dataset: { toast: kind } },
    el("span", { class: "toast-icon" }, icon(ICONS[kind], 17)),
    el("div", { class: "toast-body" }, title ? el("b", { class: "toast-title", textContent: title }) : null,
       el("span", { class: "toast-text", textContent: text }),
       detail ? el("span", { class: "toast-detail", textContent: detail, title: detail }) : null,
       action ? el("button", { type: "button", class: "toast-action", textContent: action.label,
                               onclick: () => { card.remove(); action.run(); } }) : null),
    el("button", { type: "button", class: "toast-close", textContent: "×", title: t("dlg.close"), onclick: () => card.remove() }));
  let timer;
  const start = () => { timer = setTimeout(() => card.remove(), SECONDS[kind] * 1000); };
  card.addEventListener("pointerenter", () => clearTimeout(timer));
  card.addEventListener("pointerleave", start);
  start();
  box().append(card);
  const passing = box().querySelectorAll("[data-toast]");
  if (passing.length > 4) passing[0].remove();
  return card;
}

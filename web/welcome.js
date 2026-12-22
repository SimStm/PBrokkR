// The welcome window: start from an image or without one, go on with the last material, or bring back the automatic
// draft; below, the materials saved most recently and the bundled examples. Turned off here or in Preferences, reopened
// from the File menu. Every Forge app has one with the same shape.
import { api } from "./api.js";
import { el, openDialog } from "./dialogs.js";
import { icon } from "./icons.js";
import { language, t } from "./i18n.js";

const DOCS = "https://forge.sims.dev.br/pbrokkr/docs/";
const SHOWN = 6;

export const welcomeOn = () => { try { return localStorage.getItem("pbrgen.welcome") !== "off"; } catch { return true; } };
export const setWelcome = (on) => { try { localStorage.setItem("pbrgen.welcome", on ? "on" : "off"); } catch { /* private window */ } };

export function welcomeToggle() {
  return el("label", { class: "switch" },
    el("input", { type: "checkbox", id: "welcome-show", checked: welcomeOn(), onchange: (e) => setWelcome(e.target.checked) }),
    el("span", { textContent: t("welcome.show") }));
}

const when = (seconds) => new Date(seconds * 1000).toLocaleString(language() === "pt" ? "pt-BR" : "en",
                                                                  { dateStyle: "short", timeStyle: "short" });

// last: { name, target: { path } | { example } } or null. Resolves when the window closes, after the chosen action started.
export async function welcomeDialog({ last, onImage, onProcedural, onOpen, onRecover, onLibrary }) {
  if (document.getElementById("welcome-dialog")) return;
  const [listing, draft] = await Promise.all([api("/api/library").catch(() => ({ categories: [], examples: [] })),
                                              api("/api/draft").catch(() => ({ exists: false }))]);
  const recent = listing.categories.flatMap((c) => c.materials).sort((a, b) => b.modified - a.modified).slice(0, SHOWN);
  // the procedural ones first: they work at once, the others wait for an image
  const examples = [...listing.examples].sort((a, b) => b.startsWith("proc_") - a.startsWith("proc_")).slice(0, SHOWN);
  await openDialog({
    title: t("welcome.title"), id: "welcome-dialog",
    build: (close) => {
      const go = (action) => () => { close(true); action(); };
      const square = (id, glyph, help, action, disabled = false) => el("button", { type: "button", disabled,
        dataset: { welcome: id }, onclick: go(action) },
        icon(glyph, 28), el("span", { textContent: t(`welcome.${id}`) }), el("small", { textContent: help }));
      const card = (name, target, thumb, note) => {
        const image = el("img", { alt: "", draggable: false, src: thumb });
        image.addEventListener("error", () => image.replaceWith(el("span", { class: "welcome-noimage" }, icon("image", 26))));
        return el("button", { type: "button", title: target.path || name, dataset: target.example ? { example: name } : { recent: name },
                              onclick: go(() => onOpen(target)) },
          image, el("span", {}, name, note ? el("small", { textContent: note }) : null));
      };
      return el("div", {},
        el("div", { class: "welcome-head" }, el("img", { src: "brand/pbrokkr-logo.png", alt: "PBrokkR", draggable: false }),
           el("p", { class: "muted", textContent: t("about.tagline") })),
        el("div", { class: "welcome-squares" },
          square("image", "image", t("welcome.imageHelp"), onImage),
          square("procedural", "sparkles", t("welcome.proceduralHelp"), onProcedural),
          square("continue", "history", last ? last.name : t("welcome.noLast"), () => onOpen(last.target), !last),
          square("recover", "reset", draft.exists ? `${draft.name || t("welcome.unnamed")}, ${when(draft.saved)}` : t("draft.none"),
                 onRecover, !draft.exists)),
        el("h4", { class: "form-title" }, el("span", { textContent: t("welcome.recent") }),
           el("button", { type: "button", class: "ghost", dataset: { welcome: "all" }, textContent: t("welcome.all"), onclick: go(onLibrary) })),
        recent.length ? null : el("p", { class: "muted small", textContent: t("welcome.noRecent") }),
        el("div", { class: "welcome-cards" }, ...recent.map((m) => card(m.name, { path: m.path },
          `/api/thumb?path=${encodeURIComponent(m.path)}&v=${Math.round(m.modified)}`, when(m.modified)))),
        el("h4", { class: "form-title" }, el("span", { textContent: t("lib.examples") })),
        el("div", { class: "welcome-cards" }, ...examples.map((name) => card(name, { example: name },
          `/api/thumb?example=${encodeURIComponent(name)}`))),
        el("div", { class: "welcome-foot" }, welcomeToggle(),
           el("a", { href: DOCS + (language() === "pt" ? "pt-br/" : ""), target: "_blank", rel: "noopener noreferrer" },
              t("welcome.tutorials"), icon("external", 12))));
    },
  });
}

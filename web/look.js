// The look the user picked: theme (dark, light or the system's) and density, kept in this browser and set as
// html[data-theme] / html[data-density] (web/style.css). index.html applies the stored choice before the first paint.
export const THEMES = ["dark", "light", "system"];
export const DENSITIES = ["normal", "compact"];

const listeners = [];
let visit = new URLSearchParams(window.location.search).get("theme");  // ?theme=light: this visit only (links, screenshots)
const systemLight = window.matchMedia("(prefers-color-scheme: light)");

function read(key, allowed) {
  try { const value = localStorage.getItem(key); return allowed.includes(value) ? value : allowed[0]; } catch { return allowed[0]; }
}
function write(key, value) { try { localStorage.setItem(key, value); } catch { /* private window */ } }

export const themeChoice = () => read("pbrgen.theme", THEMES);
export const density = () => read("pbrgen.density", DENSITIES);
export const theme = () => document.documentElement.dataset.theme;  // what is on screen: "dark" or "light"

export function applyLook() {
  const choice = THEMES.includes(visit) ? visit : themeChoice();
  document.documentElement.dataset.theme = choice === "system" ? (systemLight.matches ? "light" : "dark") : choice;
  document.documentElement.dataset.density = density();
  for (const listener of listeners) listener(theme());
}

export function setTheme(choice) { visit = null; write("pbrgen.theme", choice); applyLook(); }
export function setDensity(value) { write("pbrgen.density", value); applyLook(); }
// Calls back now and after every change (the 3D view draws its own background).
export function onLook(listener) { listeners.push(listener); listener(theme()); }

systemLight.addEventListener("change", applyLook);

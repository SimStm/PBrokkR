// The dock layout: a tree of splits (rows / columns) whose leaves are tab groups of panels. Pure functions only (no
// DOM), so the rules are checked in Node by tests/js/check_layout.mjs. web/dock.js draws the tree and reports drags.
//
//   tab group  { kind: "tabs", id, tabs: [panel ids], active }
//   split      { kind: "split", id, dir: "row" | "col", sizes: [percent...], children: [nodes] }

export const PANELS = ["input", "adjust", "export", "viewport", "maps", "library", "log"];
export const MIN_SHARE = 8;                    // a block is never pushed below this share of its split (percent)
export const EDGE_SHARE = { row: 0.25, col: 0.3 };  // what a panel dropped on a window edge takes
export const GROUP_EDGE = 0.28;                // outer share of a group (per side) that splits it on that side

let counter = 0;
const uid = (prefix) => `${prefix}${Date.now().toString(36)}${(counter++).toString(36)}`;
export const group = (tabs, active = tabs[0]) => ({ kind: "tabs", id: uid("g"), tabs: [...tabs], active });
export const split = (dir, sizes, children) => ({ kind: "split", id: uid("s"), dir, sizes: [...sizes], children });

export const PRESETS = {
  // the three steps as tabs on the left | preview over the library | maps on the right
  default: () => split("row", [24, 50, 26], [
    group(["input", "adjust", "export"], "input"),
    split("col", [72, 28], [group(["viewport"]), group(["library", "log"], "library")]),
    group(["maps"]),
  ]),
  // the first layout of the app: the three steps stacked on the left, preview, maps and log on the right
  classic: () => split("row", [25, 50, 25], [
    split("col", [30, 42, 28], [group(["input"]), group(["adjust"]), group(["export"])]),
    group(["viewport"]),
    split("col", [70, 30], [group(["maps"]), group(["log", "library"], "log")]),
  ]),
  // preview and maps side by side at the same size, to compare a map with the lit surface
  compare: () => split("row", [22, 39, 39], [
    group(["input", "adjust", "export", "library"], "adjust"),
    group(["viewport"]),
    split("col", [78, 22], [group(["maps"]), group(["log"])]),
  ]),
};

// The areas of the app (title bar, keys 1 2 3): one job each, with its own dock layout; the material is the same in all.
// AREA_LAYOUT is what an area shows until the user moves its panels; the presets above fit in any of them.
export const AREAS = ["material", "library", "export"];
export const AREA_LAYOUT = {
  material: () => split("row", [24, 50, 26], [group(["input", "adjust"]), group(["viewport"]), group(["maps"])]),
  library: () => split("row", [62, 38], [group(["library"]), group(["viewport"])]),
  export: () => split("row", [30, 44, 26], [group(["export"]), group(["viewport"]), group(["log"])]),
};
// The area where a panel lives, for an action that needs it while another area is open.
export const HOME = { input: "material", adjust: "material", viewport: "material", maps: "material", library: "library",
                      export: "export", log: "export" };

export function panelsOf(node) {
  return node.kind === "tabs" ? node.tabs : node.children.flatMap(panelsOf);
}

export function groupOf(node, panel) {
  if (node.kind === "tabs") return node.tabs.includes(panel) ? node : null;
  for (const child of node.children) {
    const found = groupOf(child, panel);
    if (found) return found;
  }
  return null;
}

export function findGroup(node, id) {
  if (node.kind === "tabs") return node.id === id ? node : null;
  for (const child of node.children) {
    const found = findGroup(child, id);
    if (found) return found;
  }
  return null;
}

export function findSplit(node, id) {
  if (node.kind !== "split") return null;
  if (node.id === id) return node;
  for (const child of node.children) {
    const found = findSplit(child, id);
    if (found) return found;
  }
  return null;
}

const round3 = (value) => +value.toFixed(3);

// Drops empty groups, unwraps one-child splits and merges a split into a parent of the same direction.
export function normalize(node) {
  if (node.kind === "tabs") {
    if (!node.tabs.length) return null;
    return node.tabs.includes(node.active) ? node : { ...node, active: node.tabs[0] };
  }
  const children = [];
  const sizes = [];
  node.children.forEach((child, i) => {
    const kept = normalize(child);
    if (!kept) return;
    const size = node.sizes[i] ?? 1;
    if (kept.kind === "split" && kept.dir === node.dir) {
      const total = kept.sizes.reduce((a, b) => a + b, 0) || 1;
      kept.children.forEach((grandchild, j) => {
        children.push(grandchild);
        sizes.push((size * kept.sizes[j]) / total);
      });
    } else {
      children.push(kept);
      sizes.push(size);
    }
  });
  if (!children.length) return null;
  if (children.length === 1) return children[0];
  const total = sizes.reduce((a, b) => a + b, 0) || 1;
  return { ...node, children, sizes: sizes.map((s) => round3((s * 100) / total)) };
}

function mapNode(node, fn) {
  return fn(node.kind === "split" ? { ...node, children: node.children.map((child) => mapNode(child, fn)) } : node);
}

const without = (root, panel) => mapNode(root, (node) =>
  (node.kind === "tabs" && node.tabs.includes(panel) ? { ...node, tabs: node.tabs.filter((t) => t !== panel) } : node));

export function removePanel(root, panel) {
  return normalize(without(root, panel));
}

export function setActive(root, panel) {
  return mapNode(root, (node) => (node.kind === "tabs" && node.tabs.includes(panel) ? { ...node, active: panel } : node));
}

export function setSizes(root, splitId, sizes) {
  return mapNode(root, (node) => (node.kind === "split" && node.id === splitId ? { ...node, sizes } : node));
}

// Puts `panel` (taken from wherever it is) into the group `targetId`: as a tab (zone "center", at `index`) or in a new
// split on that side of the group.
export function dockPanel(root, panel, targetId, zone, index) {
  const target = findGroup(root, targetId);
  if (!target) return root;
  if (zone !== "center" && target.tabs.length === 1 && target.tabs[0] === panel) return root;  // onto itself
  const placed = mapNode(without(root, panel), (node) => {
    if (node.kind !== "tabs" || node.id !== targetId) return node;
    if (zone === "center") {
      const tabs = [...node.tabs];
      tabs.splice(index ?? tabs.length, 0, panel);
      return { ...node, tabs, active: panel };
    }
    const fresh = group([panel]);
    const first = zone === "left" || zone === "top";
    return split(zone === "left" || zone === "right" ? "row" : "col", [50, 50], first ? [fresh, node] : [node, fresh]);
  });
  return normalize(placed) ?? root;
}

// Puts `panel` in a new full-height column (left / right) or full-width row (top / bottom) at the root: a panel
// dropped on a window edge takes that whole side of the screen.
export function dockPanelAtEdge(root, panel, edge) {
  const rest = normalize(without(root, panel));
  if (!rest) return root;  // the panel was the only one
  const dir = edge === "left" || edge === "right" ? "row" : "col";
  const share = EDGE_SHARE[dir] * 100;
  const first = edge === "left" || edge === "top";
  const fresh = group([panel]);
  return normalize(split(dir, first ? [share, 100 - share] : [100 - share, share], first ? [fresh, rest] : [rest, fresh]))
    ?? root;
}

// Dragging the border after block `i`: the block changes by `delta` (same unit as `sizes`, positive = grows) and the
// space comes from, or goes to, the LAST block; when that one is at its minimum the one before it gives (cascade).
// So a border pushes the panels beside it instead of squeezing only its neighbour. `sizes` are the sizes at the start
// of the drag; a block already below `min` is never pushed further down.
export function resizeAt(sizes, i, delta, min = MIN_SHARE) {
  const n = sizes.length;
  if (i < 0 || i >= n - 1) return sizes;
  const floor = (j) => Math.min(min, sizes[j]);
  const out = [...sizes];
  if (delta >= 0) {
    let room = 0;
    for (let j = i + 1; j < n; j++) room += sizes[j] - floor(j);
    let left = Math.min(delta, room);
    out[i] += left;
    for (let j = n - 1; j > i && left > 1e-9; j--) {
      const take = Math.min(left, sizes[j] - floor(j));
      out[j] -= take;
      left -= take;
    }
  } else {
    const give = Math.min(-delta, sizes[i] - floor(i));
    out[i] -= give;
    out[n - 1] += give;
  }
  return out.map(round3);
}

// Where a tab dropped at the point (px, py) goes, or null (outside the dock, or on a tab bar: the tab bars order
// their own tabs). Priority: a band along the dock's own edges (a new column / row at the root), then the group under
// the point: its outer 28% per side splits it on that side (the nearest side wins in corners), the middle joins it.
// `groups` are [{ id, rect: {x, y, w, h}, header }] with `header` the height of the group's tab bar.
export function dropTargetAt(px, py, dock, groups) {
  if (px < dock.x || py < dock.y || px > dock.x + dock.w || py > dock.y + dock.h) return null;
  const inside = (g) => px >= g.rect.x && px <= g.rect.x + g.rect.w && py >= g.rect.y && py <= g.rect.y + g.rect.h;
  if (groups.some((g) => inside(g) && py < g.rect.y + g.header)) return null;
  const band = (length) => Math.min(72, Math.max(36, length * 0.08));
  const bx = band(dock.w);
  const by = band(dock.h);
  // the top band starts under the tab bars of the groups along the top edge, so it never covers them
  const topInset = Math.max(0, ...groups.filter((g) => g.rect.y - dock.y < 8).map((g) => g.header));
  const near = [
    ["left", (px - dock.x) / bx], ["right", (dock.x + dock.w - px) / bx],
    ["top", (py - dock.y - topInset) / by], ["bottom", (dock.y + dock.h - py) / by],
  ].filter(([, distance]) => distance <= 1).sort((a, b) => a[1] - b[1])[0];
  if (near) return { kind: "edge", zone: near[0] };
  const hit = groups.find(inside);
  if (!hit) return null;
  const r = hit.rect;
  const rx = (px - r.x) / r.w;
  const ry = (py - r.y - hit.header) / Math.max(1, r.h - hit.header);
  const side = [["left", rx], ["right", 1 - rx], ["top", ry], ["bottom", 1 - ry]].sort((a, b) => a[1] - b[1])[0];
  return { kind: "group", group: hit.id, zone: side[1] < GROUP_EDGE ? side[0] : "center" };
}

// The screen area a drop would give the panel (what the dock highlights while dragging).
export function dropRect(target, dock, groups) {
  if (target.kind === "edge") {
    const horizontal = target.zone === "left" || target.zone === "right";
    const share = EDGE_SHARE[horizontal ? "row" : "col"];
    if (horizontal) {
      return { x: target.zone === "left" ? dock.x : dock.x + dock.w * (1 - share), y: dock.y, w: dock.w * share, h: dock.h };
    }
    return { x: dock.x, y: target.zone === "top" ? dock.y : dock.y + dock.h * (1 - share), w: dock.w, h: dock.h * share };
  }
  const hit = groups.find((g) => g.id === target.group);
  if (!hit) return null;
  const { x, y, w, h } = hit.rect;
  switch (target.zone) {
    case "left": return { x, y, w: w / 2, h };
    case "right": return { x: x + w / 2, y, w: w / 2, h };
    case "top": return { x, y, w, h: h / 2 };
    case "bottom": return { x, y: y + h / 2, w, h: h / 2 };
    default: return { x, y: y + hit.header, w, h: h - hit.header };
  }
}

// Adds a panel that is not in the layout (View > Panels), as a tab beside a sensible neighbour.
const PARTNERS = { input: ["adjust", "export"], adjust: ["input", "export"], export: ["adjust", "input"],
                   library: ["log", "input"], log: ["library", "maps"], maps: ["log"], viewport: [] };

export function addPanel(root, panel) {
  if (!root) return group([panel]);
  const present = panelsOf(root);
  if (present.includes(panel)) return setActive(root, panel);
  const partner = (PARTNERS[panel] || []).find((p) => present.includes(p));
  if (partner) return dockPanel(root, panel, groupOf(root, partner).id, "center");
  return dockPanelAtEdge(root, panel, panel === "library" || panel === "log" ? "bottom" : "right");
}

const isNumber = (value) => typeof value === "number" && Number.isFinite(value);

function wellFormed(node, depth = 0) {
  if (!node || typeof node !== "object" || depth > 12 || typeof node.id !== "string") return false;
  if (node.kind === "tabs") {
    return Array.isArray(node.tabs) && node.tabs.length > 0 && node.tabs.every((t) => typeof t === "string")
      && typeof node.active === "string";
  }
  return node.kind === "split" && (node.dir === "row" || node.dir === "col") && Array.isArray(node.children)
    && node.children.length > 0 && Array.isArray(node.sizes) && node.sizes.length === node.children.length
    && node.sizes.every((s) => isNumber(s) && s > 0) && node.children.every((c) => wellFormed(c, depth + 1));
}

// A well-formed layout (known panels, each in one place), normalised, or null.
export function checkLayout(stored) {
  if (!wellFormed(stored)) return null;
  const layout = normalize(structuredClone(stored));
  if (!layout) return null;
  const seen = new Set();
  for (const id of panelsOf(layout)) {
    if (seen.has(id) || !PANELS.includes(id)) return null;
    seen.add(id);
  }
  return layout;
}

export function loadLayout(stored, area = "material") {
  return checkLayout(stored) ?? AREA_LAYOUT[area]();
}

// ---- layout files -----------------------------------------------------------------------------------------------
// <library>/layouts/<name>.json, or a file picked anywhere on the computer:
//   { "format": "pbrgen-layout", "version": 1, "name": "My layout", "layout": <the dock tree> }
// `version` is bumped only when an older reader would misread the file; a newer version is refused.

export const LAYOUT_FORMAT = "pbrgen-layout";
export const LAYOUT_VERSION = 1;

export function layoutFile(name, layout) {
  return { format: LAYOUT_FORMAT, version: LAYOUT_VERSION, name: name.trim(), layout };
}

// { ok: true, name, layout } or { ok: false, error: "format" | "version" | "layout" }.
export function parseLayoutFile(raw) {
  if (!raw || typeof raw !== "object" || raw.format !== LAYOUT_FORMAT || !Number.isInteger(raw.version)
      || raw.version < 1 || typeof raw.name !== "string" || !raw.name.trim()) return { ok: false, error: "format" };
  if (raw.version > LAYOUT_VERSION) return { ok: false, error: "version" };
  const layout = checkLayout(raw.layout);
  if (!layout) return { ok: false, error: "layout" };
  return { ok: true, name: raw.name.trim().slice(0, 80), layout };
}

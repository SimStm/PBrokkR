// Checks the dock layout rules of web/layout.js (pure functions, no DOM). Run by tests/test_layout_js.py when Node
// is installed:  node tests/js/check_layout.mjs
import assert from "node:assert/strict";
import { fileURLToPath, pathToFileURL } from "node:url";
import path from "node:path";

const root = path.dirname(path.dirname(path.dirname(fileURLToPath(import.meta.url))));
const L = await import(pathToFileURL(path.join(root, "web", "layout.js")).href);
const sum = (values) => values.reduce((a, b) => a + b, 0);
const near = (a, b) => Math.abs(a - b) < 0.01;
let checks = 0;
const check = (name, fn) => { fn(); checks += 1; };

check("every preset holds every panel once", () => {
  for (const [name, make] of Object.entries(L.PRESETS)) {
    assert.deepEqual([...L.panelsOf(make())].sort(), [...L.PANELS].sort(), name);
    assert.ok(L.checkLayout(make()), name);
  }
});

check("areas: every panel has a home area whose layout shows it, and the 3D view is in all of them", () => {
  assert.deepEqual(Object.keys(L.AREA_LAYOUT), L.AREAS);
  for (const area of L.AREAS) {
    assert.ok(L.checkLayout(L.AREA_LAYOUT[area]()), area);
    assert.ok(L.panelsOf(L.AREA_LAYOUT[area]()).includes("viewport"), area);
  }
  for (const panel of L.PANELS) assert.ok(L.panelsOf(L.AREA_LAYOUT[L.HOME[panel]]()).includes(panel), panel);
});

check("a border pushes the panels beside it, the last one first, never below the minimum", () => {
  assert.deepEqual(L.resizeAt([25, 50, 25], 0, 10), [35, 50, 15]);        // the last block gives first
  assert.deepEqual(L.resizeAt([25, 50, 25], 0, 30), [55, 37, 8]);         // then the one before it (cascade)
  assert.deepEqual(L.resizeAt([25, 50, 25], 0, 500), [84, 8, 8]);         // both at the 8% minimum
  assert.deepEqual(L.resizeAt([25, 50, 25], 0, -10), [15, 50, 35]);       // shrinking gives to the last block
  assert.deepEqual(L.resizeAt([25, 50, 25], 0, -500), [8, 50, 42]);
  assert.deepEqual(L.resizeAt([25, 50, 25], 1, 10), [25, 60, 15]);
  assert.deepEqual(L.resizeAt([25, 50, 25], 2, 10), [25, 50, 25]);        // no border after the last block
  assert.deepEqual(L.resizeAt([5, 60, 35], 1, 100), [5, 87, 8]);          // a block already below the minimum stays
  for (const delta of [-80, -3, 0, 7, 41, 300]) assert.ok(near(sum(L.resizeAt([20, 30, 10, 40], 1, delta)), 100));
});

check("a panel dropped on a window edge takes that whole side", () => {
  const start = L.PRESETS.default();
  const left = L.dockPanelAtEdge(start, "maps", "left");
  assert.equal(left.kind, "split");
  assert.equal(left.dir, "row");
  assert.deepEqual(left.children[0].tabs, ["maps"]);                       // a full-height column at the root
  assert.ok(near(left.sizes[0], 25));
  assert.ok(near(sum(left.sizes), 100));
  const bottom = L.dockPanelAtEdge(start, "maps", "bottom");
  assert.equal(bottom.dir, "col");
  assert.deepEqual(bottom.children.at(-1).tabs, ["maps"]);                 // a full-width row at the root
  assert.ok(near(bottom.sizes.at(-1), 30));
  assert.deepEqual([...L.panelsOf(bottom)].sort(), [...L.PANELS].sort());
  const alone = L.group(["viewport"]);
  assert.equal(L.dockPanelAtEdge(alone, "viewport", "left"), alone);        // the only panel stays where it is
});

check("docking as a tab and beside a group", () => {
  const start = L.PRESETS.default();
  const steps = L.groupOf(start, "input");
  const tabbed = L.dockPanel(start, "maps", steps.id, "center", 1);
  assert.deepEqual(L.groupOf(tabbed, "maps").tabs, ["input", "maps", "adjust", "export"]);
  assert.equal(L.groupOf(tabbed, "maps").active, "maps");
  assert.equal(tabbed.children.length, 2);                                 // the emptied column is gone
  const beside = L.dockPanel(start, "maps", L.groupOf(start, "viewport").id, "right");
  assert.deepEqual([...L.panelsOf(beside)].sort(), [...L.PANELS].sort());
  const single = L.groupOf(start, "viewport");
  assert.equal(L.dockPanel(start, "viewport", single.id, "left"), start);  // onto itself: nothing changes
  assert.equal(L.dockPanel(start, "maps", "no-such-group", "center"), start);
});

check("closing, showing again and the last panel", () => {
  const start = L.PRESETS.default();
  const closed = L.removePanel(start, "log");
  assert.ok(!L.panelsOf(closed).includes("log"));
  const back = L.addPanel(closed, "log");
  assert.deepEqual(L.groupOf(back, "log").tabs, ["library", "log"]);       // beside its usual neighbour
  assert.equal(L.groupOf(L.addPanel(start, "export"), "export").active, "export");
  assert.equal(L.removePanel(L.group(["viewport"]), "viewport"), null);     // the dock refuses to close the last one
  let layout = start;
  for (const panel of L.PANELS.filter((p) => p !== "viewport")) layout = L.removePanel(layout, panel);
  assert.deepEqual(layout.tabs, ["viewport"]);
});

check("normalize merges nested splits of the same direction and unwraps single children", () => {
  const nested = L.split("row", [50, 50], [L.group(["input"]), L.split("row", [50, 50], [L.group(["maps"]), L.group(["log"])])]);
  const flat = L.normalize(nested);
  assert.equal(flat.children.length, 3);
  assert.deepEqual(flat.sizes, [50, 25, 25]);
  assert.equal(L.normalize(L.split("col", [100], [L.group(["maps"])])).kind, "tabs");
});

check("drop targets: window edges first, then the sides and the middle of a group", () => {
  const dock = { x: 0, y: 40, w: 1000, h: 600 };
  const groups = [{ id: "a", rect: { x: 0, y: 40, w: 500, h: 600 }, header: 26 },
                  { id: "b", rect: { x: 500, y: 40, w: 500, h: 600 }, header: 26 }];
  assert.deepEqual(L.dropTargetAt(10, 300, dock, groups), { kind: "edge", zone: "left" });
  assert.deepEqual(L.dropTargetAt(990, 300, dock, groups), { kind: "edge", zone: "right" });
  assert.deepEqual(L.dropTargetAt(400, 630, dock, groups), { kind: "edge", zone: "bottom" });
  assert.equal(L.dropTargetAt(250, 50, dock, groups), null);               // a tab bar orders its own tabs
  assert.deepEqual(L.dropTargetAt(250, 340, dock, groups), { kind: "group", group: "a", zone: "center" });
  assert.deepEqual(L.dropTargetAt(480, 340, dock, groups), { kind: "group", group: "a", zone: "right" });
  assert.deepEqual(L.dropTargetAt(520, 340, dock, groups), { kind: "group", group: "b", zone: "left" });
  assert.equal(L.dropTargetAt(-5, 300, dock, groups), null);
  assert.deepEqual(L.dropRect({ kind: "edge", zone: "left" }, dock, groups), { x: 0, y: 40, w: 250, h: 600 });
  assert.deepEqual(L.dropRect({ kind: "group", group: "b", zone: "left" }, dock, groups), { x: 500, y: 40, w: 250, h: 600 });
});

check("stored layouts and layout files", () => {
  const good = L.PRESETS.compare();
  assert.ok(L.checkLayout(JSON.parse(JSON.stringify(good))));
  assert.equal(L.checkLayout(null), null);
  assert.equal(L.checkLayout({ kind: "tabs", id: "g", tabs: ["nodes"], active: "nodes" }), null);        // unknown panel
  assert.equal(L.checkLayout(L.split("row", [50, 50], [L.group(["maps"]), L.group(["maps"])])), null);   // twice
  assert.equal(L.checkLayout({ kind: "split", id: "s", dir: "row", sizes: [50], children: [] }), null);
  assert.deepEqual(L.panelsOf(L.loadLayout("junk", "export")), ["export", "viewport", "log"]);           // the area's own
  assert.deepEqual(L.loadLayout(good, "export"), good);                    // what the user left there wins
  const file = JSON.parse(JSON.stringify(L.layoutFile("  My layout ", good)));
  assert.deepEqual([file.format, file.version, file.name], ["pbrgen-layout", 1, "My layout"]);
  const parsed = L.parseLayoutFile(file);
  assert.ok(parsed.ok && parsed.name === "My layout" && parsed.layout.kind === "split");
  assert.deepEqual(L.parseLayoutFile({ ...file, format: "other" }), { ok: false, error: "format" });
  assert.deepEqual(L.parseLayoutFile({ ...file, version: 2 }), { ok: false, error: "version" });
  assert.deepEqual(L.parseLayoutFile({ ...file, layout: { kind: "tabs" } }), { ok: false, error: "layout" });
  assert.deepEqual(L.parseLayoutFile("text"), { ok: false, error: "format" });
});

console.log(`layout: ${checks} groups of checks passed`);

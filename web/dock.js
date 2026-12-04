// Draws the dock layout (web/layout.js) and turns pointer drags into layout changes: tabs dragged to another group, to
// a side of a group or to a window edge; borders dragged to resize. Panel contents are existing DOM elements that are
// moved between tab groups, never rebuilt, so their state (the WebGL canvas, scroll, open help) survives.
import { dockPanel, dockPanelAtEdge, dropRect, dropTargetAt, findGroup, findSplit, panelsOf, removePanel, resizeAt,
         setActive, setSizes } from "./layout.js";

const DRAG_START_PX = 5;

export class Dock {
  // panels: { id: { element, title: () => string } }; onChange(layout) after every change made by the user.
  constructor(container, panels, onChange) {
    this.container = container;
    this.panels = panels;
    this.onChange = onChange;
    this.layout = null;
    this.maximized = null;  // panel id shown alone, or null
    this.store = document.createElement("div");  // panels that are not on screen (closed, or behind another tab)
    this.store.hidden = true;
    container.after(this.store);
    for (const panel of Object.values(panels)) this.store.append(panel.element);
    this.highlight = document.createElement("div");
    this.highlight.className = "dock-drop";
    this.highlight.hidden = true;
    document.body.append(this.highlight);
  }

  setLayout(layout, notify = false) {
    this.layout = layout;
    if (this.maximized && !panelsOf(layout).includes(this.maximized)) this.maximized = null;
    this.render();
    if (notify) this.onChange(layout);
  }

  change(layout) { this.setLayout(layout, true); }

  has(panel) { return panelsOf(this.layout).includes(panel); }

  toggleMaximize(panel) {
    this.maximized = this.maximized === panel ? null : panel;
    this.render();
  }

  render() {
    const scroll = new Map(Object.values(this.panels).map((p) => [p.element, p.element.scrollTop]));
    for (const panel of Object.values(this.panels)) this.store.append(panel.element);
    this.container.replaceChildren(this.renderNode(this.layout));
    this.container.classList.toggle("maximized", Boolean(this.maximized));
    for (const [element, top] of scroll) if (top) element.scrollTop = top;
  }

  renderNode(node) {
    if (node.kind === "tabs") return this.renderGroup(node);
    const box = document.createElement("div");
    box.className = `dock-split ${node.dir}`;
    box.dataset.split = node.id;
    node.children.forEach((child, i) => {
      const cell = document.createElement("div");
      cell.className = "dock-cell";
      cell.style.flex = `${node.sizes[i]} 1 0`;
      cell.append(this.renderNode(child));
      if (this.maximized && !panelsOf(child).includes(this.maximized)) cell.classList.add("dock-away");
      box.append(cell);
      if (i < node.children.length - 1) {
        const gutter = document.createElement("div");
        gutter.className = "dock-gutter";
        gutter.addEventListener("pointerdown", (event) => this.startResize(event, node.id, i, box));
        box.append(gutter);
      }
    });
    return box;
  }

  renderGroup(node) {
    const box = document.createElement("div");
    box.className = "dock-group";
    box.dataset.group = node.id;
    const bar = document.createElement("div");
    bar.className = "dock-tabs";
    for (const id of node.tabs) {
      const tab = document.createElement("button");
      tab.type = "button";
      tab.className = "dock-tab";
      tab.dataset.panel = id;
      tab.classList.toggle("active", id === node.active);
      const label = document.createElement("span");
      label.textContent = this.panels[id].title();
      const close = document.createElement("span");
      close.className = "dock-close";
      close.textContent = "×";
      close.addEventListener("pointerdown", (event) => event.stopPropagation());
      close.addEventListener("click", (event) => {
        event.stopPropagation();
        const next = removePanel(this.layout, id);
        if (next) this.change(next);  // the last panel cannot be closed
      });
      tab.append(label, close);
      tab.addEventListener("pointerdown", (event) => this.startTabDrag(event, id));
      tab.addEventListener("dblclick", () => this.toggleMaximize(id));
      bar.append(tab);
    }
    const body = document.createElement("div");
    body.className = "dock-body";
    body.dataset.panel = node.active;
    body.append(this.panels[node.active].element);
    box.append(bar, body);
    return box;
  }

  retitle() {
    for (const tab of this.container.querySelectorAll(".dock-tab")) {
      tab.firstElementChild.textContent = this.panels[tab.dataset.panel].title();
    }
  }

  // ---- borders -----------------------------------------------------------------------------------------------

  startResize(event, splitId, index, box) {
    if (event.button !== 0) return;
    event.preventDefault();
    const node = findSplit(this.layout, splitId);
    const start = [...node.sizes];
    const total = start.reduce((a, b) => a + b, 0);
    const row = node.dir === "row";
    const rect = box.getBoundingClientRect();
    const gutters = (start.length - 1) * (row ? box.querySelector(".dock-gutter").offsetWidth
                                              : box.querySelector(".dock-gutter").offsetHeight);
    const length = Math.max(1, (row ? rect.width : rect.height) - gutters);
    const origin = row ? event.clientX : event.clientY;
    const cells = [...box.children].filter((el) => el.classList.contains("dock-cell"));
    let sizes = start;
    const move = (e) => {
      const delta = (((row ? e.clientX : e.clientY) - origin) / length) * total;
      sizes = resizeAt(start, index, delta, (8 * total) / 100);
      cells.forEach((cell, i) => { cell.style.flex = `${sizes[i]} 1 0`; });
    };
    const stop = () => {
      window.removeEventListener("pointermove", move);
      window.removeEventListener("pointerup", stop);
      document.body.classList.remove("dock-resizing", "row", "col");
      this.layout = setSizes(this.layout, splitId, sizes);
      this.onChange(this.layout);
    };
    document.body.classList.add("dock-resizing", node.dir);
    window.addEventListener("pointermove", move);
    window.addEventListener("pointerup", stop);
  }

  // ---- tabs --------------------------------------------------------------------------------------------------

  geometry() {
    const rect = (el) => { const r = el.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height }; };
    const groups = [...this.container.querySelectorAll(".dock-group")].filter((el) => el.offsetParent !== null)
      .map((el) => ({ id: el.dataset.group, rect: rect(el), header: el.firstElementChild.offsetHeight, element: el }));
    return { dock: rect(this.container), groups };
  }

  // A drop on a tab bar: the group and the position among its tabs (before the tab whose middle is right of x).
  tabBarTarget(x, y, groups, panel) {
    const hit = groups.find((g) => x >= g.rect.x && x <= g.rect.x + g.rect.w && y >= g.rect.y && y < g.rect.y + g.header);
    if (!hit) return null;
    const tabs = [...hit.element.querySelectorAll(".dock-tab")].filter((tab) => tab.dataset.panel !== panel);
    let index = tabs.findIndex((tab) => { const r = tab.getBoundingClientRect(); return x < r.left + r.width / 2; });
    if (index < 0) index = tabs.length;
    const at = tabs[Math.min(index, tabs.length - 1)]?.getBoundingClientRect();
    const mark = at ? (index < tabs.length ? at.left : at.right) : hit.rect.x;
    return { group: hit.id, index, rect: { x: mark - 2, y: hit.rect.y, w: 4, h: hit.header } };
  }

  startTabDrag(event, panel) {
    if (event.button !== 0) return;
    const startX = event.clientX, startY = event.clientY;
    let dragging = false, ghost = null, geometry = null, target = null;
    const move = (e) => {
      if (!dragging) {
        if (Math.hypot(e.clientX - startX, e.clientY - startY) < DRAG_START_PX) return;
        dragging = true;
        if (this.maximized) { this.maximized = null; this.render(); }
        geometry = this.geometry();
        ghost = document.createElement("div");
        ghost.className = "dock-ghost";
        ghost.textContent = this.panels[panel].title();
        document.body.append(ghost);
        document.body.classList.add("dock-dragging");
      }
      // The ghost and the highlighted area follow the real pointer.
      ghost.style.transform = `translate(${e.clientX + 12}px, ${e.clientY + 14}px)`;
      const bar = this.tabBarTarget(e.clientX, e.clientY, geometry.groups, panel);
      target = bar ? { kind: "bar", ...bar } : dropTargetAt(e.clientX, e.clientY, geometry.dock, geometry.groups);
      const area = !target ? null : target.kind === "bar" ? target.rect : dropRect(target, geometry.dock, geometry.groups);
      this.highlight.hidden = !area;
      this.highlight.classList.toggle("bar", target?.kind === "bar");
      if (area) Object.assign(this.highlight.style, { left: `${area.x}px`, top: `${area.y}px`, width: `${area.w}px`, height: `${area.h}px` });
    };
    const stop = () => {
      window.removeEventListener("pointermove", move);
      window.removeEventListener("pointerup", stop);
      ghost?.remove();
      this.highlight.hidden = true;
      document.body.classList.remove("dock-dragging");
      if (!dragging) {  // a plain click: show the tab (re-rendering an active tab would swallow a double click)
        if (!event.target.closest(".dock-tab").classList.contains("active")) this.change(setActive(this.layout, panel));
        return;
      }
      if (!target) return;
      if (target.kind === "bar") this.change(dockPanel(this.layout, panel, target.group, "center", target.index));
      else if (target.kind === "edge") this.change(dockPanelAtEdge(this.layout, panel, target.zone));
      else if (findGroup(this.layout, target.group)) this.change(dockPanel(this.layout, panel, target.group, target.zone));
    };
    window.addEventListener("pointermove", move);
    window.addEventListener("pointerup", stop);
  }
}

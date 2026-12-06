/* StarCommand — app compagnon (vanilla JS, sans dépendance) */
"use strict";

// --------------------------------------------------------------------------- état global
const params = new URLSearchParams(location.search);
const config = { panels: [], layouts: [], routines: [], functions: [], mfds: [] };
let liveState = {};
let layout = null;
let screenIdx = 0;
let activePanelIdx = 0;
let editMode = params.get("edit") === "1";
let ws = null;
let wsRetry = 0;
let selectedElementId = null;
let editorTab = "elements";
let gameActions = [];
let mfdMode = params.get("mfd") || null;

const BUILTIN_FUNCTIONS = [
  "key.tap", "key.press", "key.release", "game.action", "state.set", "state.clear",
  "audio.set_default", "audio.list", "screen.capture", "wait", "event.emit",
  "log", "toast", "window.focus", "app.launch", "noop",
];
const MFD_IDS = {
  navigation: "mfd_navigation",
  energy: "mfd_energy",
  armament: "mfd_armament",
  crew: "mfd_crew"
};

// --------------------------------------------------------------------------- helpers DOM
const $ = (id) => document.getElementById(id);
function h(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === "class") node.className = v;
    else if (k === "html") node.innerHTML = v;
    else if (k.startsWith("on")) node.addEventListener(k.slice(2), v);
    else if (v !== null && v !== undefined) node.setAttribute(k, v);
  }
  for (const c of children) node.append(c.nodeType ? c : document.createTextNode(c ?? ""));
  return node;
}
function getPath(obj, path) {
  if (!path || obj == null) return undefined;
  if (path in obj) return obj[path]; // clé plate (dot-path)
  // clé plate dont la valeur est un dict : "vehicle.power" -> {engines:..}
  // "vehicle.power.engines" doit résoudre dans le dict, pas dans un objet imbriqué.
  const parts = path.split(".");
  for (let i = parts.length - 1; i >= 1; i--) {
    const flatKey = parts.slice(0, i).join(".");
    if (flatKey in obj) {
      let v = obj[flatKey];
      for (let j = i; j < parts.length; j++) {
        if (v == null) return undefined;
        v = v[parts[j]];
      }
      return v;
    }
  }
  return path.split(".").reduce((o, k) => (o == null ? undefined : o[k]), obj); // imbriquée
}
function fmtValue(value, el) {
  if (value === null || value === undefined) return "—";
  if (typeof value === "number") {
    const d = el.decimals ?? 0;
    return value.toFixed(d) + (el.unit || "");
  }
  if (typeof value === "boolean") return value ? "OUI" : "NON";
  return String(value) + (el.unit || "");
}
function uid(prefix) {
  return prefix + "-" + Math.random().toString(36).slice(2, 8);
}

// --------------------------------------------------------------------------- config
async function loadConfig() {
  const get = async (path) => (await fetch(path)).json();
  config.panels = await get("/api/panels");
  config.layouts = await get("/api/layouts");
  config.routines = await get("/api/routines");
  config.functions = await get("/api/functions");
  await loadMfdLayouts();
  try { gameActions = (await get("/api/actions")).actions || []; } catch { gameActions = []; }
}
async function loadMfdLayouts() {
  try {
    const r = await fetch("/api/mfd/layouts");
    config.mfds = (await r.json()) || [];
  } catch (e) {
    config.mfds = [];
  }
}
function renderMfdSelector() {
  const sel = $("mfd-mode");
  if (!sel) return;
  sel.addEventListener("change", () => {
    const v = sel.value;
    history.replaceState(null, "", "?mfd=" + v);
    selectLayout();
    renderNav();
    renderPanel();
    renderEditor();
  });
}

function selectLayout() {
  if (mfdMode && config.mfds) {
    const found = config.mfds.find((l) => l.id === MFD_IDS[mfdMode] || l.id === mfdMode);
    if (found) {
      layout = found;
      const wantedScreen = parseInt(params.get("screen") || "1", 10);
      screenIdx = Math.min(Math.max(0, wantedScreen - 1), layout.screens.length - 1);
      const screen = layout.screens[screenIdx];
      activePanelIdx = Math.min(screen.active || 0, Math.max(0, screen.panels.length - 1));
      return;
    }
  }
  const wanted = params.get("layout");
  layout = (wanted && config.layouts.find((l) => l.id === wanted)) || config.layouts[0] || null;
  if (!layout) return;
  if (!layout.screens || !layout.screens.length) layout.screens = [{ index: 1, name: "Écran 1", panels: [], active: 0 }];
  const wantedScreen = parseInt(params.get("screen") || "1", 10);
  screenIdx = Math.min(Math.max(0, wantedScreen - 1), layout.screens.length - 1);
  const screen = layout.screens[screenIdx];
  activePanelIdx = Math.min(screen.active || 0, Math.max(0, screen.panels.length - 1));
}
function currentScreen() { return layout ? layout.screens[screenIdx] : null; }
function currentPanel() {
  const s = currentScreen();
  if (!s || !s.panels.length) return null;
  const id = s.panels[Math.min(activePanelIdx, s.panels.length - 1)];
  return config.panels.find((p) => p.id === id) || null;
}
function panelById(id) { return config.panels.find((p) => p.id === id); }

// --------------------------------------------------------------------------- rendu nav
function renderNav() {
  const nav = $("nav");
  nav.innerHTML = "";
  const s = currentScreen();
  if (!layout || !s) return;
  const navCfg = s.nav || {};
  const vertical = navCfg.orientation === "vertical";
  nav.classList.toggle("vertical", vertical);
  const arrowColor = navCfg.arrow_color || "#4fc3f7";
  const tabColor = navCfg.tab_color || "#1e88e5";
  const arrows = s.panels.length > 1 && navCfg.show_arrows !== false;
  const showTabs = navCfg.show_tabs !== false;
  const pos = navCfg.arrow_position || "ends";

  const arrow = (dir, label) => {
    const b = h("button", { class: "nav-arrow", onclick: () => shiftPanel(dir) }, label);
    b.style.color = arrowColor;
    return b;
  };
  const aPrev = arrow(-1, vertical ? "▲" : "◀");
  const aNext = arrow(1, vertical ? "▼" : "▶");

  const tabs = h("div", { class: "nav-tabs" });
  s.panels.forEach((pid, i) => {
    const p = panelById(pid);
    const tab = h("button", { class: "nav-tab" + (i === activePanelIdx ? " active" : ""), onclick: () => setPanel(i) }, (p && p.name) || pid);
    if (i === activePanelIdx) { if (vertical) tab.style.borderLeftColor = tabColor; else tab.style.borderBottomColor = tabColor; }
    tabs.append(tab);
  });

  // swipe
  if (navCfg.swipe !== false) {
    let startX = null, startY = null;
    nav.addEventListener("touchstart", (e) => { startX = e.touches[0].clientX; startY = e.touches[0].clientY; }, { passive: true });
    nav.addEventListener("touchend", (e) => {
      if (startX === null) return;
      const dx = e.changedTouches[0].clientX - startX;
      const dy = e.changedTouches[0].clientY - startY;
      const horiz = vertical ? dy : dx;
      const other = vertical ? dx : dy;
      if (Math.abs(horiz) > 40 && Math.abs(horiz) > Math.abs(other)) shiftPanel(horiz < 0 ? 1 : -1);
      startX = startY = null;
    }, { passive: true });
  }

  const bothBefore = (pos === "left" || pos === "top");
  const bothAfter = (pos === "right" || pos === "bottom");
  if (arrows && (bothBefore || pos === "ends")) nav.append(aPrev);
  if (arrows && bothBefore) nav.append(aNext);
  if (showTabs) nav.append(tabs);
  if (arrows && (bothAfter || pos === "ends")) nav.append(aNext);
  if (arrows && bothAfter) nav.append(aPrev);
}

function setPanel(i) {
  const s = currentScreen();
  if (!s || !s.panels.length) return;
  activePanelIdx = ((i % s.panels.length) + s.panels.length) % s.panels.length;
  s.active = activePanelIdx;
  saveLayout();
  renderNav();
  renderPanel();
}
function shiftPanel(dir) { setPanel(activePanelIdx + dir); }

// --------------------------------------------------------------------------- rendu panel
function renderPanel() {
  const area = $("panel-area");
  area.innerHTML = "";
  const panel = currentPanel();
  if (!panel) {
    area.append(h("div", { style: "padding:20px;color:var(--text-dim)" }, "Aucun panel — ouvre le mode édition (⚙) pour en créer un."));
    return;
  }
  const grid = panel.grid || { cols: 8, rows: 4 };
  const gridEl = h("div", { class: "panel-grid" + (editMode ? " editing" : "") });
  gridEl.style.gridTemplateColumns = `repeat(${grid.cols}, 1fr)`;
  gridEl.style.gridTemplateRows = `repeat(${grid.rows}, 1fr)`;
  gridEl.dataset.cols = grid.cols;
  gridEl.dataset.rows = grid.rows;
  gridEl.dataset.panelId = panel.id;
  for (const el of panel.elements || []) {
    const node = renderElement(el, panel);
    gridEl.append(node);
  }
  area.append(gridEl);
  if (editMode) attachEditorDrag(gridEl, panel);
}

function renderElement(el, panel) {
  const node = h("div", { class: `el ${el.type}` + (el.ptt ? " ptt" : "") + (el.id === selectedElementId ? " selected" : "") });
  node.style.gridColumn = `${el.x + 1} / span ${el.w}`;
  node.style.gridRow = `${el.y + 1} / span ${el.h}`;
  if (el.color) node.style.borderColor = el.color;
  node.dataset.elId = el.id;
  if (el.type === "button") {
    if (el.icon) node.append(h("div", { class: "icon" }, el.icon));
    if (el.label) node.append(h("div", { class: "label" }, el.label));
    if (!editMode) {
      if (el.ptt) {
        node.addEventListener("pointerdown", (e) => { e.preventDefault(); node.classList.add("pressed"); wsSend({ type: "ptt", state: true }); });
        const up = () => { node.classList.remove("pressed"); wsSend({ type: "ptt", state: false }); };
        node.addEventListener("pointerup", up);
        node.addEventListener("pointerleave", up);
        node.addEventListener("pointercancel", up);
      } else {
        node.addEventListener("pointerdown", (e) => { e.preventDefault(); node.classList.add("pressed"); pressElement(el, panel); });
        const up = () => { node.classList.remove("pressed"); releaseElement(el, panel); };
        node.addEventListener("pointerup", up);
        node.addEventListener("pointerleave", up);
        node.addEventListener("pointercancel", up);
      }
    } else {
      node.addEventListener("click", () => selectElement(el.id));
    }
  } else if (el.type === "indicator") {
    node.append(h("div", { class: "ind-label" }, el.label || el.path || ""));
    const valueNode = h("div", { class: "ind-value" }, "—");
    valueNode.dataset.path = el.path || "";
    node.append(valueNode);
    if (el.kind === "bar") {
      const bar = h("div", { class: "ind-bar" }, h("div", { style: "width:0%" }));
      bar.dataset.path = el.path || "";
      node.append(bar);
    }
    if (el.kind === "bool") node.dataset.path = el.path || "";
    if (editMode) node.addEventListener("click", () => selectElement(el.id));
  }
  if (editMode) node.append(h("div", { class: "resize-handle" }));
  return node;
}

function pressElement(el, panel) {
  wsSend({ type: "button", panel: panel.id, element: el.id, action: "press" });
}
function releaseElement(el, panel) {
  wsSend({ type: "button", panel: panel.id, element: el.id, action: "release" });
}

// --------------------------------------------------------------------------- indicateurs live
function updateIndicators() {
  document.querySelectorAll(".el.indicator").forEach((node) => {
    const el = findElementByNode(node);
    if (!el) return;
    const value = getPath(liveState, el.path || "");
    const valueNode = node.querySelector(".ind-value");
    if (valueNode) valueNode.textContent = fmtValue(value, el);
    if (el.kind === "bar") {
      const bar = node.querySelector(".ind-bar > div");
      if (bar) {
        const min = el.min ?? 0, max = el.max ?? 100;
        const pct = typeof value === "number" ? Math.max(0, Math.min(100, ((value - min) / (max - min || 1)) * 100)) : 0;
        bar.style.width = pct + "%";
        bar.style.background = el.color || "var(--accent)";
      }
    }
    if (el.kind === "bool") {
      node.classList.toggle("on", !!value);
      node.classList.toggle("off", !value);
    }
  });
}
function findElementByNode(node) {
  const panel = currentPanel();
  if (!panel) return null;
  const valueNode = node.querySelector(".ind-value");
  const path = valueNode ? valueNode.dataset.path : node.dataset.path;
  return (panel.elements || []).find((e) => e.type === "indicator" && (e.path || "") === path) || null;
}

// --------------------------------------------------------------------------- WebSocket
function connect() {
  const proto = location.protocol === "https:" ? "wss:" : "ws:";
  ws = new WebSocket(`${proto}//${location.host}/ws`);
  ws.onopen = () => {
    wsRetry = 0;
    $("conn-dot").classList.add("ok");
    wsSend({ type: "hello", name: params.get("name") || "compagnon" });
  };
  ws.onmessage = (e) => {
    let msg;
    try { msg = JSON.parse(e.data); } catch { return; }
    onWsMessage(msg);
  };
  ws.onclose = () => {
    $("conn-dot").classList.remove("ok");
    setTimeout(connect, Math.min(10000, 500 * (2 ** wsRetry++)));
  };
}
function wsSend(obj) {
  if (ws && ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify(obj));
}
function onWsMessage(msg) {
  switch (msg.type) {
    case "hello":
      liveState = msg.state || {};
      updateIndicators();
      updateStatus();
      break;
    case "state":
      liveState = msg.data || {};
      updateIndicators();
      updateStatus();
      break;
    case "event":
      onEvent(msg);
      break;
    case "log":
      addLog(msg.level || "info", msg.message);
      break;
    case "toast":
      showToast(msg.message, msg.duration || 3);
      break;
    case "routine_status":
      break;
    case "config_changed":
      loadConfig().then(() => { selectLayout(); renderNav(); renderPanel(); });
      break;
  }
}
function onEvent(msg) {
  // les événements importants déclenchent un toast
  const toasts = {
    "actor.dead": "☠ Mort",
    "actor.downed": "⚠ Incapacités",
    "vehicle.landed": "🛬 Atterrissage",
    "vehicle.took_off": "🛫 Décollage",
    "vehicle.boost_critical": "⚠ Boost critique",
  };
  if (toasts[msg.event]) showToast(toasts[msg.event], 2.5);
}
function updateStatus() {
  const host = liveState.__host || {};
  const tel = host.telemetry_connected ? "télémétrie ✓" : "télémétrie ✗";
  $("status-text").textContent = `${tel} · ${host.frames ?? 0} frames · ${host.clients ?? 0} client(s)`;
}
function showToast(message, duration) {
  const t = h("div", { class: "toast" }, message);
  $("toast-area").append(t);
  setTimeout(() => t.remove(), (duration || 3) * 1000);
}
function addLog(level, message) {
  const lines = $("log-lines");
  const time = new Date().toLocaleTimeString();
  lines.append(h("div", { class: `line ${level}` }, `[${time}] ${message}`));
  while (lines.children.length > 200) lines.firstChild.remove();
}

// --------------------------------------------------------------------------- édition : drag & resize
function attachEditorDrag(gridEl, panel) {
  const cols = (panel.grid || { cols: 8 }).cols;
  const rows = (panel.grid || { rows: 4 }).rows;
  for (const node of gridEl.querySelectorAll(".el")) {
    const el = (panel.elements || []).find((e) => e.id === node.dataset.elId);
    if (!el) continue;
    node.addEventListener("pointerdown", (e) => {
      if (e.target.classList.contains("resize-handle")) { startResize(e, node, el, gridEl, cols, rows); return; }
      startDrag(e, node, el, gridEl, cols, rows);
    });
  }
}
function gridCoords(gridEl, e) {
  const rect = gridEl.getBoundingClientRect();
  const pad = 6;
  const cols = +gridEl.dataset.cols || 8;
  const rows = +gridEl.dataset.rows || 4;
  const innerW = rect.width - pad * 2;
  const innerH = rect.height - pad * 2;
  const x = Math.floor(((e.clientX - rect.left - pad) / innerW) * cols);
  const y = Math.floor(((e.clientY - rect.top - pad) / innerH) * rows);
  return { x, y };
}
function startDrag(e, node, el, gridEl, cols, rows) {
  e.preventDefault();
  const move = (ev) => {
    const { x, y } = gridCoords(gridEl, ev);
    el.x = Math.max(0, Math.min(cols - el.w, x));
    el.y = Math.max(0, Math.min(rows - el.h, y));
    node.style.gridColumn = `${el.x + 1} / span ${el.w}`;
    node.style.gridRow = `${el.y + 1} / span ${el.h}`;
    syncEditorFields();
  };
  const up = () => {
    window.removeEventListener("pointermove", move);
    window.removeEventListener("pointerup", up);
  };
  window.addEventListener("pointermove", move);
  window.addEventListener("pointerup", up);
}
function startResize(e, node, el, gridEl, cols, rows) {
  e.preventDefault();
  const move = (ev) => {
    const { x, y } = gridCoords(gridEl, ev);
    el.w = Math.max(1, Math.min(cols - el.x, x - el.x + 1));
    el.h = Math.max(1, Math.min(rows - el.y, y - el.y + 1));
    node.style.gridColumn = `${el.x + 1} / span ${el.w}`;
    node.style.gridRow = `${el.y + 1} / span ${el.h}`;
    syncEditorFields();
  };
  const up = () => {
    window.removeEventListener("pointermove", move);
    window.removeEventListener("pointerup", up);
  };
  window.addEventListener("pointermove", move);
  window.addEventListener("pointerup", up);
}

// --------------------------------------------------------------------------- édition : panneau latéral
function selectElement(id) {
  selectedElementId = id;
  document.querySelectorAll(".el.selected").forEach((n) => n.classList.remove("selected"));
  const node = document.querySelector(`.el[data-el-id="${id}"]`);
  if (node) node.classList.add("selected");
  renderEditor();
}
function currentSelectedElement() {
  const panel = currentPanel();
  if (!panel || !selectedElementId) return null;
  return (panel.elements || []).find((e) => e.id === selectedElementId) || null;
}
function renderEditor() {
  const body = $("editor-body");
  body.innerHTML = "";
  if (editorTab === "elements") renderEditorElements(body);
  else if (editorTab === "panel") renderEditorPanel(body);
  else renderEditorLayout(body);
}
function renderEditorElements(body) {
  const panel = currentPanel();
  if (!panel) { body.append(h("div", { class: "hint" }, "Aucun panel sélectionné.")); return; }
  body.append(h("div", { class: "section-title" }, `Éléments de « ${panel.name} »`));
  const list = h("div", {});
  for (const el of panel.elements || []) {
    const row = h("div", { class: "item-row" + (el.id === selectedElementId ? " selected" : ""), onclick: () => selectElement(el.id) },
      h("span", { class: "grow" }, `${el.type === "button" ? "🔘" : "📊"} ${el.label || el.path || el.id}`),
      h("button", { title: "supprimer", onclick: (e) => { e.stopPropagation(); removeElement(el.id); } }, "✕"));
    list.append(row);
  }
  body.append(list);
  const sel = currentSelectedElement();
  if (!sel) { body.append(h("div", { class: "hint" }, "Sélectionne un élément ci-dessus ou dans le panel pour éditer ses propriétés.")); return; }
  body.append(h("div", { class: "section-title" }, "Propriétés"));
  const f = (label, key, value, opts = {}) => {
    const input = h("input", { value: value ?? "", "data-key": key, ...(opts.attrs || {}) });
    input.addEventListener("change", () => {
      sel[key] = opts.numeric ? (parseFloat(input.value) || 0) : input.value;
      if (key === "label" || key === "path" || key === "icon") renderPanel();
    });
    return h("div", { class: "field" }, h("label", {}, label), input);
  };
  body.append(f("Libellé", "label", sel.label));
  const typeRow = h("div", { class: "field-row" });
  typeRow.append(f("Couleur", "color", sel.color || ""));
  body.append(typeRow);
  const posRow = h("div", { class: "field-row" });
  for (const [k, label] of [["x", "X"], ["y", "Y"], ["w", "L"], ["h", "H"]]) {
    const input = h("input", { type: "number", min: k === "w" || k === "h" ? 1 : 0, value: sel[k], "data-key": k });
    input.addEventListener("change", () => { sel[k] = +input.value || 0; renderPanel(); });
    posRow.append(h("div", { class: "field" }, h("label", {}, label), input));
  }
  body.append(posRow);
  if (sel.type === "button") {
    body.append(f("Icône (emoji)", "icon", sel.icon || ""));
    const ptt = h("div", { class: "field" }, h("label", {}, "PTT (maintenir pour parler)"),
      h("input", { type: "checkbox", "data-key": "ptt" }));
    ptt.querySelector("input").checked = !!sel.ptt;
    ptt.querySelector("input").addEventListener("change", (e) => { sel.ptt = e.target.checked; });
    body.append(ptt);
    body.append(h("div", { class: "section-title" }, "Liaison (bind)"));
    const kindSel = h("select", { "data-key": "bind_kind" },
      h("option", { value: "" }, "— aucune —"),
      h("option", { value: "function" }, "Fonction intégrée"),
      h("option", { value: "custom" }, "Fonction personnalisée"),
      h("option", { value: "routine" }, "Routine"));
    kindSel.value = (sel.bind && sel.bind.kind) || "";
    kindSel.addEventListener("change", () => {
      sel.bind = { kind: kindSel.value, id: "", params: {} };
      renderEditor();
    });
    body.append(h("div", { class: "field" }, h("label", {}, "Type"), kindSel));
    if (sel.bind && sel.bind.kind) {
      const idSel = h("select", { "data-key": "bind_id" });
      const options = sel.bind.kind === "function" ? BUILTIN_FUNCTIONS
        : sel.bind.kind === "custom" ? config.functions.map((x) => x.id)
        : config.routines.map((x) => x.id);
      for (const opt of options) idSel.append(h("option", { value: opt }, opt));
      if (sel.bind.id && !options.includes(sel.bind.id)) idSel.append(h("option", { value: sel.bind.id }, sel.bind.id));
      idSel.value = sel.bind.id;
      idSel.addEventListener("change", () => { sel.bind.id = idSel.value; });
      body.append(h("div", { class: "field" }, h("label", {}, "Cible"), idSel));
      const paramsTa = h("textarea", { "data-key": "bind_params" }, JSON.stringify(sel.bind.params || {}, null, 2));
      paramsTa.addEventListener("change", () => {
        try { sel.bind.params = JSON.parse(paramsTa.value || "{}"); } catch { /* ignore */ }
      });
      body.append(h("div", { class: "field" }, h("label", {}, "Paramètres (JSON)"), paramsTa));
      if (sel.bind.kind === "function" && sel.bind.id === "game.action") {
        const dl = h("datalist", { id: "dl-actions" });
        for (const a of gameActions) dl.append(h("option", { value: a.action_name }, a.category || ""));
        body.append(dl);
      }
    }
  } else if (sel.type === "indicator") {
    const kindSel = h("select", { "data-key": "kind" },
      h("option", { value: "value" }, "Valeur (texte)"),
      h("option", { value: "bar" }, "Barre"),
      h("option", { value: "bool" }, "Booléen (on/off)"));
    kindSel.value = sel.kind || "value";
    kindSel.addEventListener("change", () => { sel.kind = kindSel.value; renderPanel(); });
    body.append(h("div", { class: "field" }, h("label", {}, "Type"), kindSel));
    body.append(f("Chemin état (ex : actor.health)", "path", sel.path || ""));
    const row2 = h("div", { class: "field-row" });
    row2.append(f("Min", "min", sel.min ?? 0, { numeric: true }));
    row2.append(f("Max", "max", sel.max ?? 100, { numeric: true }));
    body.append(row2);
    const row3 = h("div", { class: "field-row" });
    row3.append(f("Décimales", "decimals", sel.decimals ?? 0, { numeric: true }));
    row3.append(f("Unité", "unit", sel.unit || ""));
    body.append(row3);
  }
  body.append(h("div", { class: "hint" },
    "Chemin état : actor.health, vehicle.speed, vehicle.h2_fuel, actor.uec, game.fps, local.*, system.* …"));
}
function syncEditorFields() {
  // resynchronise les valeurs des champs depuis l'objet (après drag/resize)
  const panel = currentPanel();
  const sel = currentSelectedElement();
  if (!panel || !sel) return;
  const body = $("editor-body");
  for (const input of body.querySelectorAll("[data-key]")) {
    const key = input.dataset.key;
    if (["x", "y", "w", "h"].includes(key)) {
      if (document.activeElement !== input) input.value = sel[key];
    }
  }
}
function renderEditorPanel(body) {
  const panel = currentPanel();
  if (!panel) { body.append(h("div", { class: "hint" }, "Aucun panel.")); return; }
  body.append(h("div", { class: "section-title" }, "Panel"));
  const nameInput = h("input", { value: panel.name });
  nameInput.addEventListener("change", () => { panel.name = nameInput.value; });
  body.append(h("div", { class: "field" }, h("label", {}, "Nom"), nameInput));
  const gridRow = h("div", { class: "field-row" });
  const cols = h("input", { type: "number", min: 1, value: (panel.grid || {}).cols || 8 });
  const rows = h("input", { type: "number", min: 1, value: (panel.grid || {}).rows || 4 });
  cols.addEventListener("change", () => { panel.grid = { cols: +cols.value || 8, rows: +rows.value || 4 }; });
  rows.addEventListener("change", () => { panel.grid = { cols: +cols.value || 8, rows: +rows.value || 4 }; });
  gridRow.append(h("div", { class: "field" }, h("label", {}, "Colonnes"), cols));
  gridRow.append(h("div", { class: "field" }, h("label", {}, "Lignes"), rows));
  body.append(gridRow);
  body.append(h("div", { class: "section-title" }, "Actions"));
  const actions = h("div", {});
  actions.append(h("button", { class: "btn", style: "margin:4px 6px 0 0;padding:6px 10px;cursor:pointer", onclick: duplicatePanel }, "Dupliquer"));
  actions.append(h("button", { class: "btn", style: "margin:4px 0 0 0;padding:6px 10px;cursor:pointer", onclick: deletePanel }, "Supprimer"));
  body.append(actions);
  body.append(h("div", { class: "hint" }, "Les formats (variantes de disposition par taille d'écran) : duplique le panel puis ajuste la grille et les positions."));
}
function renderEditorLayout(body) {
  if (!layout) { body.append(h("div", { class: "hint" }, "Aucun layout.")); return; }
  body.append(h("div", { class: "section-title" }, "Layout"));
  const nameInput = h("input", { value: layout.name });
  nameInput.addEventListener("change", () => { layout.name = nameInput.value; });
  body.append(h("div", { class: "field" }, h("label", {}, "Nom"), nameInput));
  body.append(h("div", { class: "section-title" }, "Écrans"));
  layout.screens.forEach((s, i) => {
    const row = h("div", { class: "item-row" + (i === screenIdx ? " selected" : ""), onclick: () => { screenIdx = i; renderNav(); renderPanel(); renderEditor(); } },
      h("span", { class: "grow" }, `Écran ${s.index} — ${s.name || ""} (${s.panels.length} panel(s))`),
      h("button", { title: "supprimer", onclick: (e) => { e.stopPropagation(); removeScreen(i); } }, "✕"));
    body.append(row);
  });
  body.append(h("button", { style: "margin-top:6px;padding:6px 10px;cursor:pointer", onclick: addScreen }, "+ Ajouter un écran"));
  // panels de l'écran courant
  const s = currentScreen();
  body.append(h("div", { class: "section-title" }, `Panels — écran ${s.index}`));
  s.panels.forEach((pid, i) => {
    const p = panelById(pid);
    const row = h("div", { class: "item-row" },
      h("span", { class: "grow" }, `${i + 1}. ${p ? p.name : pid}`),
      h("button", { onclick: () => moveScreenPanel(i, -1) }, "↑"),
      h("button", { onclick: () => moveScreenPanel(i, 1) }, "↓"),
      h("button", { onclick: () => removeScreenPanel(i) }, "✕"));
    body.append(row);
  });
  const addSel = h("select", {});
  for (const p of config.panels) addSel.append(h("option", { value: p.id }, p.name));
  addSel.addEventListener("change", () => { s.panels.push(addSel.value); renderNav(); renderPanel(); renderEditor(); });
  body.append(h("div", { class: "field" }, h("label", {}, "Ajouter un panel"), addSel));
  // nav config
  body.append(h("div", { class: "section-title" }, "Bande de navigation"));
  const nav = s.nav = s.nav || {};
  const chk = (label, key, def = true) => {
    const c = h("input", { type: "checkbox" });
    c.checked = nav[key] !== undefined ? nav[key] : def;
    c.addEventListener("change", () => { nav[key] = c.checked; });
    return h("label", { style: "display:block;margin:4px 0;font-size:0.85em" }, `${label} `, c);
  };
  body.append(chk("Afficher les flèches", "show_arrows"));
  body.append(chk("Afficher les onglets", "show_tabs"));
  body.append(chk("Changement par glissement (swipe)", "swipe"));
  const orient = h("select", {});
  orient.append(h("option", { value: "horizontal" }, "Horizontale"), h("option", { value: "vertical" }, "Verticale"));
  orient.value = nav.orientation || "horizontal";
  orient.addEventListener("change", () => { nav.orientation = orient.value; renderNav(); });
  body.append(h("div", { class: "field" }, h("label", {}, "Orientation"), orient));
  const apos = h("select", {});
  for (const [v, l] of [["ends", "Flèches aux extrémités"], ["left", "Flèches à gauche"], ["right", "Flèches à droite"], ["top", "Flèches en haut"], ["bottom", "Flèches en bas"]])
    apos.append(h("option", { value: v }, l));
  apos.value = nav.arrow_position || "ends";
  apos.addEventListener("change", () => { nav.arrow_position = apos.value; renderNav(); });
  body.append(h("div", { class: "field" }, h("label", {}, "Position des flèches"), apos));
  const tabColor = h("input", { type: "color", value: nav.tab_color || "#1e88e5" });
  tabColor.addEventListener("change", () => { nav.tab_color = tabColor.value; renderNav(); });
  body.append(h("div", { class: "field" }, h("label", {}, "Couleur onglets"), tabColor));
  const arrowColor = h("input", { type: "color", value: nav.arrow_color || "#4fc3f7" });
  arrowColor.addEventListener("change", () => { nav.arrow_color = arrowColor.value; renderNav(); });
  body.append(h("div", { class: "field" }, h("label", {}, "Couleur flèches"), arrowColor));
}

// --------------------------------------------------------------------------- édition : actions
function removeElement(id) {
  const panel = currentPanel();
  if (!panel) return;
  panel.elements = (panel.elements || []).filter((e) => e.id !== id);
  if (selectedElementId === id) selectedElementId = null;
  renderPanel();
  renderEditor();
}
function addElement(type) {
  const panel = currentPanel();
  if (!panel) { showToast("Sélectionne d'abord un panel (onglet Layout)"); return; }
  const grid = panel.grid || { cols: 8, rows: 4 };
  const id = uid(type === "button" ? "btn" : "ind");
  const el = type === "button"
    ? { id, type: "button", x: 0, y: 0, w: 2, h: 1, label: "Nouveau bouton", icon: "🔘", color: "#4fc3f7", ptt: false, bind: { kind: "", id: "", params: {} } }
    : { id, type: "indicator", kind: "value", x: 0, y: 1, w: 2, h: 1, label: "Nouvel indicateur", path: "actor.health", decimals: 0, unit: "", min: 0, max: 100 };
  panel.elements = panel.elements || [];
  panel.elements.push(el);
  selectedElementId = id;
  renderPanel();
  renderEditor();
}
async function duplicatePanel() {
  const panel = currentPanel();
  if (!panel) return;
  await fetch(`/api/panels/${panel.id}/duplicate`, { method: "POST" });
  showToast("Panel dupliqué");
}
async function deletePanel() {
  const panel = currentPanel();
  if (!panel) return;
  if (!confirm(`Supprimer le panel « ${panel.name} » ?`)) return;
  await fetch(`/api/panels/${panel.id}`, { method: "DELETE" });
  showToast("Panel supprimé");
}
function addScreen() {
  if (!layout) return;
  const n = layout.screens.length + 1;
  layout.screens.push({ index: n, name: `Écran ${n}`, panels: [], active: 0, nav: {} });
  renderEditor();
}
function removeScreen(i) {
  if (!layout || layout.screens.length <= 1) return;
  layout.screens.splice(i, 1);
  if (screenIdx >= layout.screens.length) screenIdx = layout.screens.length - 1;
  renderNav(); renderPanel(); renderEditor();
}
function moveScreenPanel(i, dir) {
  const s = currentScreen();
  const j = i + dir;
  if (j < 0 || j >= s.panels.length) return;
  [s.panels[i], s.panels[j]] = [s.panels[j], s.panels[i]];
  renderNav(); renderPanel(); renderEditor();
}
function removeScreenPanel(i) {
  const s = currentScreen();
  s.panels.splice(i, 1);
  if (activePanelIdx >= s.panels.length) activePanelIdx = Math.max(0, s.panels.length - 1);
  renderNav(); renderPanel(); renderEditor();
}
async function savePanel() {
  const panel = currentPanel();
  if (!panel) { showToast("Aucun panel à enregistrer"); return; }
  const res = await fetch(`/api/panels/${panel.id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(panel),
  });
  if (res.ok) showToast("Panel enregistré ✓");
  else showToast("Erreur d'enregistrement");
}
async function saveLayout() {
  if (!layout) return;
  await fetch(`/api/layouts/${layout.id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(layout),
  });
}

// --------------------------------------------------------------------------- démarrage
function setupEditor() {
  $("edit-toggle").addEventListener("click", () => setEditMode(!editMode));
  $("btn-edit-exit").addEventListener("click", () => setEditMode(false));
  $("btn-save").addEventListener("click", savePanel);
  $("btn-add-button").addEventListener("click", () => addElement("button"));
  $("btn-add-indicator").addEventListener("click", () => addElement("indicator"));
  for (const btn of $("editor-tabs").querySelectorAll("button")) {
    btn.addEventListener("click", () => {
      editorTab = btn.dataset.tab;
      $("editor-tabs").querySelectorAll("button").forEach((b) => b.classList.toggle("active", b === btn));
      renderEditor();
    });
  }
  // clic sur la barre de statut -> log drawer
  $("status-bar").addEventListener("click", () => $("log-drawer").classList.toggle("open"));
}
function setEditMode(on) {
  editMode = on;
  $("editor").classList.toggle("hidden", !on);
  $("edit-toggle").textContent = on ? "✕" : "⚙";
  renderPanel();
  if (on) renderEditor();
}

(async function init() {
  setupEditor();
  await loadConfig();
  selectLayout();
  renderMfdSelector();
  renderNav();
  renderPanel();
  setEditMode(editMode);
  connect();
  // rafraîchir la liste des actions jeu périodiquement
  setInterval(async () => {
    try { gameActions = (await (await fetch("/api/actions")).json()).actions || []; } catch { /* ignore */ }
  }, 30000);
})();

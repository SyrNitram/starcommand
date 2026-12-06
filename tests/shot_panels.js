/* Captures d'écran des panneaux MFD dans l'app (Edge headless + CDP).
 *
 * Le host doit tourner sur 127.0.0.1:8090 (mock télémétrie recommandé).
 * Usage :
 *   node tests/shot_panels.js [dossier-sortie]
 */
const { spawn } = require("child_process");
const fs = require("fs");
const path = require("path");
const WebSocket = require("ws");

const EDGE = "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe";
const BASE = "http://127.0.0.1:8090";
const OUT = process.argv[2] || "tests/shots";

// [fichier, layout, écran, index-panel-actif, édition, description]
const SHOTS = [
  ["vaisseau-1-navigation", "layout-mfd-vaisseau", 1, 0, true,  "MFD Navigation (éditeur)"],
  ["vaisseau-1-systeme",    "layout-mfd-vaisseau", 1, 1, true,  "MFD Système (éditeur)"],
  ["vaisseau-1-puissance",  "layout-mfd-vaisseau", 1, 2, true,  "MFD Puissance (éditeur)"],
  ["vaisseau-2-boucliers",  "layout-mfd-vaisseau", 2, 0, true,  "MFD Boucliers (éditeur)"],
  ["vaisseau-2-armement",   "layout-mfd-vaisseau", 2, 1, true,  "MFD Armement (éditeur)"],
  ["vaisseau-2-alertes",    "layout-mfd-vaisseau", 2, 2, true,  "MFD Alertes (éditeur)"],
  ["pied-1-pied",           "layout-mfd-pied",     1, 0, true,  "MFD À Pied (éditeur)"],
  ["pied-1-vitals",         "layout-mfd-pied",     1, 1, true,  "MFD Vitalité (éditeur)"],
  ["pied-2-position",       "layout-mfd-pied",     2, 0, true,  "MFD Position (éditeur)"],
  ["normal-vaisseau",       "layout-mfd-vaisseau", 1, 0, false, "MFD Vaisseau (normal)"],
  ["normal-pied",           "layout-mfd-pied",     1, 0, false, "MFD À Pied (normal)"],
];

async function setActive(layoutId, screen, active) {
  const get = await fetch(`${BASE}/api/layouts/${layoutId}`);
  const d = await get.json();
  d.screens[screen - 1].active = active;
  const put = await fetch(`${BASE}/api/layouts/${layoutId}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(d),
  });
  if (put.status !== 200) throw new Error(`PUT layout ${layoutId} -> ${put.status}`);
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function cdp(ws) {
  let id = 0;
  const pending = new Map();
  ws.on("message", (data) => {
    const msg = JSON.parse(data.toString());
    if (msg.id && pending.has(msg.id)) {
      pending.get(msg.id)(msg);
      pending.delete(msg.id);
    }
  });
  return (method, params = {}) => new Promise((resolve, reject) => {
    const mid = ++id;
    pending.set(mid, (msg) => {
      if (msg.error) reject(new Error(`${method}: ${JSON.stringify(msg.error)}`));
      else resolve(msg.result || {});
    });
    ws.send(JSON.stringify({ id: mid, method, params }));
  });
}

async function main() {
  fs.mkdirSync(OUT, { recursive: true });
  const prof = path.resolve(OUT, ".edge-prof");
  fs.rmSync(prof, { recursive: true, force: true }); // pas de cache HTTP entre runs
  const edge = spawn(EDGE, [
    "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
    "--remote-debugging-port=9222", `--user-data-dir=${prof}`,
    "--window-size=430,932", "--force-device-scale-factor=2", "about:blank",
  ], { stdio: "ignore" });

  // attendre le port de debug
  let target;
  for (let i = 0; i < 50; i++) {
    await sleep(300);
    try {
      const res = await fetch("http://127.0.0.1:9222/json/list");
      const list = await res.json();
      target = list.find((t) => t.type === "page");
      if (target) break;
    } catch { /* pas encore prêt */ }
  }
  if (!target) { console.error("Edge : port debug injoignable"); edge.kill(); process.exit(1); }

  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((r) => ws.on("open", r));
  const call = cdp(ws);
  await call("Page.enable");

  let pass = 0, fail = 0;
  const check = (name, ok, detail = "") => {
    if (ok) { pass++; console.log(`  OK  ${name}`); }
    else { fail++; console.log(`  XX  ${name}  [${detail}]`); }
  };

  for (const [name, layoutId, screen, active, edit, desc] of SHOTS) {
    await setActive(layoutId, screen, active);
    const layout = await (await fetch(`${BASE}/api/layouts/${layoutId}`)).json();
    const panelId = layout.screens[screen - 1].panels[active];
    const panel = await (await fetch(`${BASE}/api/panels/${panelId}`)).json();
    const url = `${BASE}/?layout=${layoutId}&screen=${screen}${edit ? "&edit=1" : ""}`;
    await call("Page.navigate", { url });
    await sleep(4500); // temps réel : fetch config + WS + état 10 Hz

    // assertions DOM
    const dom = await call("Runtime.evaluate", {
      expression: `JSON.stringify({
        els: document.querySelectorAll('#panel-area .el').length,
        btns: document.querySelectorAll('#panel-area .el.button').length,
        inds: document.querySelectorAll('#panel-area .el.indicator').length,
        live: [...document.querySelectorAll('.ind-value')].filter(v => v.textContent !== '—').length,
        total: document.querySelectorAll('.ind-value').length,
        status: document.querySelector('#status-text')?.textContent || '',
        editorTitle: document.querySelector('#editor .section-title')?.textContent || '',
        editorHidden: document.querySelector('#editor')?.classList.contains('hidden')
      })`,
      returnByValue: true,
    });
    const d = JSON.parse(dom.result.value);
    const nEls = (panel.elements || []).length;
    const nBtns = (panel.elements || []).filter((e) => e.type === "button").length;
    const nInds = nEls - nBtns;
    check(`${name} : ${nEls} éléments rendus`, d.els === nEls && d.btns === nBtns && d.inds === nInds,
      JSON.stringify(d));
    check(`${name} : télémétrie connectée`, d.status.includes("télémétrie ✓"), d.status);
    check(`${name} : indicateurs live`, d.total > 0 && d.live > 0,
      `${d.live}/${d.total}`);
    if (edit) {
      check(`${name} : éditeur ouvert sur « ${panel.name} »`,
        !d.editorHidden && d.editorTitle.includes(panel.name), d.editorTitle);
    }

    const shot = await call("Page.captureScreenshot", { format: "png" });
    if (!shot || !shot.data) throw new Error(`capture ${name}: ${JSON.stringify(shot)}`);
    const file = path.join(OUT, `${name}.png`);
    fs.writeFileSync(file, Buffer.from(shot.data, "base64"));
    console.log(`      ${name}.png  (${desc})`);
  }
  console.log(`\nTests : ${pass} réussis, ${fail} échoués`);

  ws.close();
  edge.kill();
  console.log(`OK — ${SHOTS.length} captures dans ${OUT}`);
  process.exit(fail > 0 ? 1 : 0);
}

main().catch((e) => { console.error(e); process.exit(1); });

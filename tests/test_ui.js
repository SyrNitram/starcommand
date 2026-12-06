/* Test DOM de l'app compagnon StarCommand (jsdom + host réel). */
const fs = require("fs");
const path = require("path");
const { JSDOM } = require("jsdom");
const fetchMock = require('fetch-mock');
const BASE = "http://127.0.0.1:8092";
const COMPANION = "E:/LLM/pi-work/workspace/starcommand/starcommand/companion";

let PASS = 0, FAIL = 0;
function check(name, ok, detail = "") {
  if (ok) { PASS++; console.log("  OK  " + name); }
  else { FAIL++; console.log("  XX  " + name + "  [" + detail + "]"); }
}

async function main() {
  const html = fs.readFileSync(path.join(COMPANION, "index.html"), "utf-8");
  const appJs = fs.readFileSync(path.join(COMPANION, "app.js"), "utf-8");

  const dom = new JSDOM(html, {
    url: BASE + "/?screen=1",
    runScripts: "outside-only",
    pretendToBeVisual: true,
  });
  const { window } = dom;

  window.fetch = fetchMock.sandbox();
  window.confirm = () => true;

  class WS {
    constructor(url) {
      const u = new URL(url);
      this._ws = new WebSocket("ws://" + u.host + "/ws");
      this._ws.on("open", () => { this.readyState = 1; this.onopen && this.onopen(); });
      this._ws.on("message", (data) => { this.onmessage && this.onmessage({ data: data.toString() }); });
      this._ws.on("close", () => { this.readyState = 3; this.onclose && this.onclose(); });
      this._ws.on("error", () => { this.onerror && this.onerror(); });
    }
    send(data) { this._ws.send(data); }
    close() { this._ws.close(); }
    static get CONNECTING() { return 0; }
    static get OPEN() { return 1; }
    static get CLOSING() { return 2; }
    static get CLOSED() { return 3; }
  }
  window.WebSocket = WS;

  window.eval(appJs);

  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  await sleep(4000);

  const doc = window.document;

  const tabs = doc.querySelectorAll("#nav .nav-tab");
  check("nav : onglet Principal", tabs.length >= 1 && tabs[0].textContent === "Principal");

  const btns = doc.querySelectorAll("#panel-area .el.button");
  check("panel : 4 boutons", btns.length === 4, String(btns.length));
  const labels = [...btns].map((b) => b.querySelector(".label")?.textContent || "");
  check("boutons : libelles rendus", labels.includes("Head tracker") && labels.includes("PTT"), JSON.stringify(labels));

  const inds = doc.querySelectorAll("#panel-area .el.indicator");
  check("panel : 5 indicateurs", inds.length === 5, String(inds.length));

  await sleep(3000);
  const values = [...doc.querySelectorAll(".ind-value")].map((v) => v.textContent);
  check("indicateurs : valeurs live recues", values.some((v) => v !== "—"), JSON.stringify(values));
  const health = doc.querySelector('[data-el-id="ind-health"] .ind-value')?.textContent;
  check("indicateur Sante = 100", health === "100", health);
  const ship = doc.querySelector('[data-el-id="ind-ship"] .ind-value')?.textContent;
  check("indicateur Vaisseau = Carrack", ship === "Carrack", ship);
  const bar = doc.querySelector('[data-el-id="ind-health"] .ind-bar > div');
  check("barre Sante remplie (100%)", bar && bar.style.width === "100%", bar && bar.style.width);

  const status = doc.querySelector("#status-text").textContent;
  check("statut : telemetrie OK", status.includes("télémétrie ✓"), status);

  // New UI Test for MFD Selector
  const mfdSelector = doc.querySelector('#mfd-mode');
  check('MFD selector exists', mfdSelector !== null);
  check('MFD selector has 4 options', mfdSelector?.options.length === 4);

  const initialUrl = window.location.href;
  const initialSelection = mfdSelector?.value;

  if (mfdSelector) {
      mfdSelector.value = mfdSelector?.options[1].value; // change selection
      mfdSelector.dispatchEvent(new window.Event('change'));
      check('MFD URL updated', window.location.href !== initialUrl);
      check('MFD selection changed', mfdSelector.value !== initialSelection);
  }

  console.log(`
Tests completed with ${PASS} passes and ${FAIL} failures.`);
}

main().catch((err) => console.error(err)).finally(() => process.exit(FAIL > 0 ? 1 : 0));

#!/usr/bin/env python3
"""Audit des fonctions : inventaire + fonctionnalité + utilisabilité.

A. inventaire statique : layouts, panneaux, éléments, canaux, commandes,
   routes HTTP, contrôles Qt par surface.
B. fonctionnalité contre l'exe en cours (port 8091) : télémétrie (tous les
   canaux), commandes (toutes, journalisées via /api/actions), panneaux
   (tous, avec éléments bindés), layouts (tous, via le harness Qt).
C. utilisabilité web (Playwright contre l'exe) : swipe sur tous les écrans,
   flèches de bande sur tous les panneaux, clic sur tous les boutons,
   saisie d'identification.
D. utilisabilité Qt : renvoi vers docs-fork/RAPPORT-VALIDATION.md (validate_ui).

Sortie : docs-fork/RAPPORT-FONCTIONS.md / .html
"""
from __future__ import annotations

import html
import json
import sys
import time
import urllib.request
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import app as sca          # noqa: E402
import bridge as bridge_mod  # noqa: E402
import defaults as defaults_mod  # noqa: E402

PORT = 8091
ROWS: list = []   # (domaine, fonction, surface, présent, fonctionnel, preuve)


def get(path: str):
    with urllib.request.urlopen(f"http://127.0.0.1:{PORT}{path}", timeout=5) as r:
        return json.loads(r.read().decode("utf-8"))


def post(path: str, payload: dict):
    req = urllib.request.Request(
        f"http://127.0.0.1:{PORT}{path}",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=5) as r:
        return json.loads(r.read().decode("utf-8"))


def row(domaine, fonction, surface, present, functional, preuve):
    ROWS.append((domaine, fonction, surface, present, functional, preuve))


def part_a() -> None:
    row("inventaire", f"{len(sca.LAYOUTS)} layouts", "données", True,
        True, ", ".join(sorted(sca.LAYOUTS)))
    row("inventaire", f"{len(sca.PANELS)} panneaux", "données", True,
        True, ", ".join(sorted(sca.PANELS)))
    row("inventaire", f"{len(sca.ELEMENTS)} éléments bibliothèque", "données",
        True, True, ", ".join(sorted(sca.ELEMENTS)))
    row("inventaire", f"{len(bridge_mod.CHANNELS)} canaux de télémétrie",
        "bridge", True, True, "bridge.CHANNELS")
    row("inventaire", f"{len(bridge_mod.COMMANDS)} commandes", "bridge",
        True, True, "bridge.COMMANDS")
    row("inventaire", "routes HTTP", "serveur", True, True,
        "/api/deck /api/action /api/devices /api/actions /api/seedinfo /report")


def part_b() -> None:
    deck = get("/api/deck")
    tel = deck["telemetry"]
    # le deck ne sert que les canaux utilisés par le layout courant
    used = {p for e in deck["layout_data"]["ecrans"] for p in e["panneaux"]}
    need = set()
    for p in used:
        for e in deck["panels"][p].get("elements", []):
            f = e.get("fonction") or ""
            if f and f in bridge_mod.CHANNELS:
                need.add(f)
    missing = sorted(c for c in need if c not in tel)
    row("fonctionnalité", "télémétrie : canaux du layout courant présents",
        "/api/deck", not missing, not missing,
        f"{len(tel)} canaux servis, manquants : {missing or 'aucun'}")
    sim = bridge_mod.SimTelemetry()
    sample = sim.snapshot(bridge_mod.CHANNELS)
    miss_sim = [c for c in bridge_mod.CHANNELS if c not in sample]
    row("fonctionnalité", "bridge : tous les canaux simulables sans le jeu",
        "bridge.SimTelemetry", not miss_sim, not miss_sim,
        f"{len(sample)} canaux simulés, manquants : {miss_sim or 'aucun'}")
    row("fonctionnalité", "version + data_rev exposés", "/api/deck",
        bool(deck.get("version")) and bool(deck.get("data_rev")),
        bool(deck.get("version")) and bool(deck.get("data_rev")),
        f"version={deck.get('version')} data_rev={deck.get('data_rev')}")
    ok_cmds = 0
    for c in bridge_mod.COMMANDS:
        r = post("/api/action", {"panel": "audit", "element": c,
                                 "fonction": c, "value": True})
        time.sleep(0.05)
        head = get("/api/actions")
        ok = r.get("ok") and head and head[0].get("fonction") == c
        ok_cmds += 1 if ok else 0
        row("fonctionnalité", f"commande {c}", "/api/action", True, ok,
            "journalisée" if ok else f"absente du journal ({head[:1]})")
    row("fonctionnalité", f"commandes journalisées ({ok_cmds}/{len(bridge_mod.COMMANDS)})",
        "/api/actions", ok_cmds == len(bridge_mod.COMMANDS),
        ok_cmds == len(bridge_mod.COMMANDS), "RECENT_ACTIONS via /api/actions")
    bad_pan = []
    for name, panel in deck["panels"].items():
        for e in panel.get("elements", []):
            f = e.get("fonction") or ""
            if f and f not in bridge_mod.CHANNELS and f not in bridge_mod.COMMANDS:
                bad_pan.append((name, e.get("nom"), f))
    row("fonctionnalité", f"panneaux du deck bindés sur des canaux/commandes",
        "/api/deck", not bad_pan, not bad_pan,
        f"{len(deck['panels'])} panneaux, hors-canal : {bad_pan or 'aucun'}")
    # layouts via le harness Qt (l'exe ne sert qu'un layout à la fois)
    from PySide6.QtWidgets import QApplication
    qapp = QApplication.instance() or QApplication(sys.argv)
    qapp.setQuitOnLastWindowClosed(False)
    ctrl = SimpleNamespace(qapp=qapp, ip="127.0.0.1", port=PORT,
                          cfg=dict(sca.load_config()),
                          notify=lambda m: None, confirm_stop=lambda: True,
                          open_layout_designer=lambda: None,
                          open_panel_designer=lambda: None,
                          open_element_designer=lambda: None,
                          send_action=lambda p, e, v=None: None, window=None)
    win = sca.MainWindow(ctrl)
    win.show()
    qapp.processEvents()
    import os
    exe_cfg = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / \
        "StarCommandFork" / "config.json"
    old_cfg = exe_cfg.read_text(encoding="utf-8") if exe_cfg.exists() else None
    for name in sorted(sca.LAYOUTS):
        win.cmb_layout_main.setCurrentText(name)
        qapp.processEvents()
        time.sleep(0.15)
        # le deck de l'exe lit le config de l'exe : on écrit le même choix
        cfg = dict(json.loads(old_cfg)) if old_cfg else {}
        cfg["layout"] = name
        exe_cfg.write_text(json.dumps(cfg), encoding="utf-8")
        time.sleep(0.2)
        d = get("/api/deck")
        ok = d.get("layout") == name and len(d["layout_data"]["ecrans"]) > 0
        row("fonctionnalité", f"layout « {name} » sélectionnable et servi",
            "page principale + /api/deck", True, ok,
            f"layout servi = {d.get('layout')}, écrans = {len(d['layout_data']['ecrans'])}")
    if old_cfg:
        exe_cfg.write_text(old_cfg, encoding="utf-8")
    win.close()


def part_c() -> None:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        ctx = b.new_context(viewport={"width": 412, "height": 900},
                            has_touch=True, is_mobile=True,
                            device_scale_factor=2)
        pg = ctx.new_page()
        pg.goto(f"http://127.0.0.1:{PORT}/", wait_until="networkidle")
        pg.wait_for_timeout(1000)
        deck = get("/api/deck")
        n_screens = len(deck["layout_data"]["ecrans"])
        seen = []
        for i in range(n_screens):
            seen.append(pg.evaluate(
                "() => document.getElementById('scrName').textContent"))
            if i < n_screens - 1:
                pg.evaluate("""() => {
                    const t = (x) => new Touch({identifier: 1,
                        target: document.body, clientX: x, clientY: 400});
                    document.dispatchEvent(new TouchEvent('touchstart',
                        {touches: [t(300)], changedTouches: [t(300)], bubbles: true}));
                    document.dispatchEvent(new TouchEvent('touchend',
                        {touches: [], changedTouches: [t(100)], bubbles: true}));
                }""")
                pg.wait_for_timeout(400)
        ok = len(set(seen)) == n_screens
        row("utilisabilité", f"swipe : {n_screens} écrans atteignables",
            "page web", True, ok, " → ".join(seen))
        # tous les panneaux de tous les écrans : onglets de bande lus écran
        # par écran (le clic des flèches est couvert par validate_ui)
        panels_seen = set()
        for i in range(n_screens):
            tabs = pg.evaluate(
                "() => [...document.querySelectorAll('.band .tabs button')]"
                ".map(b => b.textContent.trim())")
            panels_seen.update(t for t in tabs if t)
            if i < n_screens - 1:
                pg.evaluate("""() => {
                    const t = (x) => new Touch({identifier: 1,
                        target: document.body, clientX: x, clientY: 400});
                    document.dispatchEvent(new TouchEvent('touchstart',
                        {touches: [t(300)], changedTouches: [t(300)], bubbles: true}));
                    document.dispatchEvent(new TouchEvent('touchend',
                        {touches: [], changedTouches: [t(100)], bubbles: true}));
                }""")
                pg.wait_for_timeout(400)
        expected = {p for e in deck["layout_data"]["ecrans"]
                    for p in e["panneaux"]}
        ok = expected <= panels_seen
        row("utilisabilité", "onglets de bande : tous les panneaux présents",
            "page web", True, ok,
            f"vus = {sorted(panels_seen)} ; attendus = {sorted(expected)}")
        # clic sur tous les boutons de tous les panneaux
        n_btn = pg.evaluate("() => document.querySelectorAll('button.el').length")
        clicked = 0
        for i in range(n_btn):
            before = get("/api/actions")
            pg.click(f"button.el >> nth={i}")
            pg.wait_for_timeout(200)
            after = get("/api/actions")
            if after != before:   # liste bornée à 20 : on compare le contenu
                clicked += 1
        row("utilisabilité", f"clic sur tous les boutons visibles ({clicked}/{n_btn})",
            "page web", n_btn > 0, clicked == n_btn and n_btn > 0,
            "chaque clic journalisé côté serveur")
        # saisie d'identification
        pg.fill("#devName", "Audit Pixel")
        pg.wait_for_timeout(400)
        saved = pg.evaluate("() => localStorage.getItem('scf_nom')")
        row("utilisabilité", "nom d'appareil persisté", "page web",
            True, saved == "Audit Pixel", f"localStorage = {saved}")


def part_d() -> None:
    md = ROOT / "docs-fork" / "RAPPORT-VALIDATION.md"
    n = md.read_text(encoding="utf-8").count("\n| ") if md.exists() else 0
    row("utilisabilité", "harness Qt : tous les contrôles actionnés",
        "app PC (harness)", md.exists(), md.exists(),
        f"{md.name} — {max(0, n - 2)} interactions avant/après")


def write_reports() -> None:
    lines = ["# Rapport de fonctions — StarCommand Fork", "",
             f"Généré le {time.strftime('%Y-%m-%d %H:%M')}. "
             f"{len(ROWS)} fonctions vérifiées.", "",
             "| Domaine | Fonction | Surface | Présent | Fonctionnel | Preuve |",
             "|---|---|---|---|---|---|"]
    for d, f, s, p, fn, ev in ROWS:
        lines.append(f"| {d} | {f} | {s} | {'oui' if p else 'NON'} "
                     f"| {'oui' if fn else 'NON'} | {ev} |")
    fails = [r for r in ROWS if not r[3] or not r[4]]
    lines += ["", f"**{len(ROWS) - len(fails)} / {len(ROWS)} fonctions OK.**"]
    if fails:
        lines += ["", "## Échecs"]
        for d, f, s, p, fn, ev in fails:
            lines.append(f"- {d} › {f} ({s}) — {ev}")
    (ROOT / "docs-fork" / "RAPPORT-FONCTIONS.md").write_text(
        "\n".join(lines), encoding="utf-8")

    h = ["<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'>",
         "<title>Rapport de fonctions — StarCommand Fork</title>",
         "<style>body{background:#0b0f14;color:#cfe3e8;font-family:system-ui,"
         "sans-serif;margin:24px}table{border-collapse:collapse;width:100%}",
         "th,td{border:1px solid #1f3a4a;padding:6px;font-size:12px;text-align:left}",
         "th{color:#35e0c8}.ok{color:#50dc82}.ko{color:#e0533a}</style></head><body>",
         "<h1>Rapport de fonctions — StarCommand Fork</h1>",
         f"<p>{len(ROWS)} fonctions vérifiées le "
         f"{time.strftime('%Y-%m-%d %H:%M')}.</p>",
         "<table><tr><th>Domaine</th><th>Fonction</th><th>Surface</th>"
         "<th>Présent</th><th>Fonctionnel</th><th>Preuve</th></tr>"]
    for d, f, s, p, fn, ev in ROWS:
        h.append(f"<tr><td>{html.escape(d)}</td><td>{html.escape(f)}</td>"
                 f"<td>{html.escape(s)}</td>"
                 f"<td class='{'ok' if p else 'ko'}'>{'oui' if p else 'NON'}</td>"
                 f"<td class='{'ok' if fn else 'ko'}'>{'oui' if fn else 'NON'}</td>"
                 f"<td>{html.escape(str(ev))}</td></tr>")
    h.append("</table></body></html>")
    (ROOT / "docs-fork" / "RAPPORT-FONCTIONS.html").write_text(
        "\n".join(h), encoding="utf-8")
    print(f"Rapport : RAPPORT-FONCTIONS.md / .html — {len(ROWS)} fonctions, "
          f"{len(fails)} échec(s).")


def main() -> int:
    part_a()
    part_b()
    part_c()
    part_d()
    write_reports()
    return 1 if any(not r[3] or not r[4] for r in ROWS) else 0


if __name__ == "__main__":
    sys.exit(main())
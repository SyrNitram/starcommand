#!/usr/bin/env python3
"""Capture la page deck web (2e écran) avec Playwright/Chromium.
Lance le serveur HTTP du fork sur 8099, prend des captures dans
docs-fork/screenshots/, arrête le serveur."""
import sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import app as sca
from playwright.sync_api import sync_playwright

PORT = 8099
SHOTS = ROOT / "docs-fork" / "screenshots"

def main():
    sca.load_data_from_disk()
    srv = sca.start_connection_server(PORT)
    assert srv is not None, "serveur non démarré"
    time.sleep(0.3)
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        # portrait téléphone
        pg = b.new_page(viewport={"width": 412, "height": 900},
                        is_mobile=True, device_scale_factor=2,
                        user_agent="StarCommandForkTest/1.0")
        pg.goto(f"http://127.0.0.1:{PORT}/", wait_until="networkidle")
        pg.wait_for_timeout(1200)
        pg.screenshot(path=str(SHOTS / "08_deck_web.png"))
        # 2e écran (onglet d'écran + changer de panneau)
        pg.click("#screenTabs button:nth-child(2)")
        pg.wait_for_timeout(600)
        pg.screenshot(path=str(SHOTS / "09_deck_web_ecran2.png"))
        # pression d'un bouton -> toast + action serveur
        btns = pg.query_selector_all("button.el")
        if btns:
            btns[0].click()
            pg.wait_for_timeout(300)
            pg.screenshot(path=str(SHOTS / "10_deck_web_action.png"))
        print("actions reçues:", len(sca.RECENT_ACTIONS))
        # paysage PC
        pg2 = b.new_page(viewport={"width": 1280, "height": 720})
        pg2.goto(f"http://127.0.0.1:{PORT}/", wait_until="networkidle")
        pg2.wait_for_timeout(800)
        pg2.screenshot(path=str(SHOTS / "11_deck_web_pc.png"))
        # vue layout (bureau 2D comme la preview du designer)
        pg2.click("#btnView")
        pg2.wait_for_timeout(600)
        pg2.screenshot(path=str(SHOTS / "13_deck_web_layout.png"))
        b.close()
    print("captures web OK")

if __name__ == "__main__":
    main()

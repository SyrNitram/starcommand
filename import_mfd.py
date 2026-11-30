#!/usr/bin/env python3
"""Importe les panneaux + layouts MFD générés par le host (starcommand/data/)
dans le mock-up (starcommand-mockup/), en convertissant le format.

Host  : {id, name, grid, elements:[{id,type,kind,x,y,w,h,label,path,min,max,unit,color}]}
Mockup: {elements:[{type,nom,fonction,props}]}
Layout host  : {screens:[{index,name,panels[],nav{orientation,arrow_position,show_tabs,tab_color}}]}
Layout mockup: {ecrans:[{num,nom,bande{position,fleches,onglets_nom,couleur},panneaux[]}], rectangles:[...]}
"""
import json
from pathlib import Path

HOST = Path("E:/LLM/pi-work/workspace/starcommand/data")
MOCK = Path("E:/LLM/pi-work/workspace/starcommand-mockup")
PANELS = MOCK / "panels"
LAYOUTS = MOCK / "layouts"
PANELS.mkdir(exist_ok=True)
LAYOUTS.mkdir(exist_ok=True)

NAV_POS = {"horizontal": "haut", "vertical": "gauche"}
ARROW = {"ends": "extrémités", "start": "début", "end": "fin"}

# --- 1. panneaux MFD -> format mockup ---
id_to_name = {}
imported_panels = []
for f in sorted(HOST.glob("panels/mfd-*.json")):
    d = json.loads(f.read_text(encoding="utf-8"))
    pid = d.get("id", f.stem)
    name = d.get("name", f.stem)
    id_to_name[pid] = name
    els = []
    for e in d.get("elements", []):
        els.append({
            "type": e.get("type", "Bouton"),
            "nom": e.get("label", e.get("id", "?")),
            "fonction": e.get("path", ""),
            "props": {
                "kind": e.get("kind"),
                "x": e.get("x"), "y": e.get("y"), "w": e.get("w"), "h": e.get("h"),
                "min": e.get("min"), "max": e.get("max"),
                "unit": e.get("unit"), "color": e.get("color"),
            },
        })
    # évite la collision casse-insensible : on supprime TOUT fichier au même nom (casse ignorée)
    target = PANELS / f"{name}.json"
    for existing in PANELS.glob("*.json"):
        if existing.stem.lower() == name.lower():
            existing.unlink()
    target.write_text(json.dumps({"elements": els}, indent=2, ensure_ascii=False), encoding="utf-8")
    imported_panels.append(name)
    print("panel :", name, f"({len(els)} éléments)")

# --- 2. layouts MFD -> format mockup ---
imported_layouts = []
for f in sorted(HOST.glob("layouts/layout-mfd-*.json")):
    d = json.loads(f.read_text(encoding="utf-8"))
    ecrans, rectangles = [], []
    for i, s in enumerate(d.get("screens", [])):
        nav = s.get("nav", {})
        num = s.get("index", i + 1)
        nom = s.get("name", f"Écran {num}")
        ecrans.append({
            "num": num,
            "nom": nom,
            "bande": {
                "position": NAV_POS.get(nav.get("orientation", "horizontal"), "haut"),
                "fleches": ARROW.get(nav.get("arrow_position", "ends"), "extrémités"),
                "onglets_nom": nav.get("show_tabs", True),
                "couleur": nav.get("tab_color", "#35e0c8"),
            },
            "panneaux": [id_to_name.get(p, p) for p in s.get("panels", [])],
        })
        rectangles.append({
            "x": 20 + i * 40, "y": 20, "pouce": 27, "ratio": "16:9",
            "orientation": "paysage", "num_ecran": num, "nom": nom,
        })
    name = d.get("name", f.stem)
    target = LAYOUTS / f"{name}.json"
    for existing in LAYOUTS.glob("*.json"):
        if existing.stem.lower() == name.lower():
            existing.unlink()
    target.write_text(json.dumps({"ecrans": ecrans, "rectangles": rectangles},
                                 indent=2, ensure_ascii=False), encoding="utf-8")
    imported_layouts.append(name)
    print("layout:", name, f"({len(ecrans)} écrans)")

# --- 3. layout par défaut = MFD Vaisseau ---
cfg_path = MOCK / "config.json"
cfg = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.exists() else {}
if imported_layouts:
    cfg["layout"] = "MFD Vaisseau" if "MFD Vaisseau" in imported_layouts else imported_layouts[0]
    cfg_path.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
    print("layout par défaut ->", cfg["layout"])

print("\nIMPORT TERMINÉ")
print("panneaux :", ", ".join(imported_panels))
print("layouts  :", ", ".join(imported_layouts))

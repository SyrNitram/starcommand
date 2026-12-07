# -*- coding: utf-8 -*-
"""Dump le contenu par défaut (defaults.py) en JSON dans panels/ elements/
layouts/, en purgeant les anciens fichiers. C'est ce dossier qui est la
source de vérité (règle du workspace) et ce que le build embarque.

Usage :  .venv/Scripts/python tools/write_defaults.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import defaults  # noqa: E402

DIRS = {"panels": defaults.PANELS, "elements": defaults.ELEMENTS,
        "layouts": defaults.LAYOUTS}


def safe(name: str) -> str:
    return "".join(c if c.isalnum() or c in " -_" else "_" for c in name).strip() or "sans_nom"


def main() -> None:
    for folder, data in DIRS.items():
        d = ROOT / folder
        d.mkdir(parents=True, exist_ok=True)
        for f in d.glob("*.json"):
            f.unlink()
        for name, val in data.items():
            (d / f"{safe(name)}.json").write_text(
                json.dumps(val, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"{folder}: {len(data)} fichiers")


if __name__ == "__main__":
    main()
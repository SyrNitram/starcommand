# -*- coding: utf-8 -*-
"""Contenu par défaut du fork (EX-8) : panneaux / éléments / layouts.

Source unique : ce module est écrit une fois, puis :
  - importé par ``app.py`` comme valeurs par défaut in-code ;
  - dumpé en JSON (panels/ elements/ layouts/) par ``tools/write_defaults.py``,
    qui est aussi ce que le build PyInstaller embarque et seede au premier
    lancement.

Canaux et commandes : voir ``bridge.py`` (CHANNELS / COMMANDS). Les noms de
canaux utilisés ici existent tous dans ``bridge.CHANNELS``.
"""

# --------------------------------------------------------------------------- #
# Panneaux : un panneau = une grille d'éléments (x, y, w, h en cellules)
# --------------------------------------------------------------------------- #
PANELS = {
    "MFD Navigation": {"elements": [
        {"type": "indicator", "nom": "VITESSE", "fonction": "vehicle.physics.speed",
         "props": {"kind": "value", "x": 0, "y": 0, "w": 4, "h": 2, "unit": " m/s", "color": "#4fc3f7"}},
        {"type": "indicator", "nom": "ALT", "fonction": "vehicle.physics.altitude",
         "props": {"kind": "value", "x": 4, "y": 0, "w": 2, "h": 2, "unit": " m", "color": "#ffb74d"}},
        {"type": "indicator", "nom": "HDG", "fonction": "vehicle.physics.heading",
         "props": {"kind": "value", "x": 6, "y": 0, "w": 2, "h": 2, "unit": "°", "color": "#ffb74d"}},
        {"type": "indicator", "nom": "VS", "fonction": "vehicle.physics.vertical_speed",
         "props": {"kind": "value", "x": 0, "y": 2, "w": 2, "h": 1, "unit": " m/s", "color": "#4fc3f7"}},
        {"type": "indicator", "nom": "G", "fonction": "vehicle.physics.gforce",
         "props": {"kind": "value", "x": 2, "y": 2, "w": 2, "h": 1, "unit": " G", "color": "#ffb74d"}},
        {"type": "indicator", "nom": "RADAR", "fonction": "vehicle.radar.altitude",
         "props": {"kind": "value", "x": 4, "y": 2, "w": 2, "h": 1, "unit": " m", "color": "#4fc3f7"}},
        {"type": "indicator", "nom": "ATMOS", "fonction": "vehicle.atmos.density",
         "props": {"kind": "value", "x": 6, "y": 2, "w": 2, "h": 1, "unit": "", "color": "#4fc3f7"}},
        {"type": "indicator", "nom": "MODE", "fonction": "vehicle.mode",
         "props": {"kind": "value", "x": 0, "y": 3, "w": 2, "h": 1, "unit": "", "color": "#4fc3f7"}},
        {"type": "button", "nom": "BOOST", "fonction": "vehicle.actions.boost.toggle",
         "props": {"x": 0, "y": 4, "w": 2, "h": 1, "color": "#ffb74d"}},
        {"type": "button", "nom": "BOOST OFF", "fonction": "vehicle.actions.boost.off",
         "props": {"x": 2, "y": 4, "w": 2, "h": 1, "color": "#e57373"}},
        {"type": "button", "nom": "TRAINES", "fonction": "vehicle.actions.gear.toggle",
         "props": {"x": 4, "y": 4, "w": 2, "h": 1, "color": "#4fc3f7"}},
        {"type": "button", "nom": "PHARES", "fonction": "vehicle.actions.lights.toggle",
         "props": {"x": 6, "y": 4, "w": 2, "h": 1, "color": "#ffb74d"}},
    ]},
    "MFD Puissance": {"elements": [
        {"type": "indicator", "nom": "QUANTUM", "fonction": "vehicle.fuel.quantum",
         "props": {"kind": "bar", "x": 0, "y": 0, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#b39ddb"}},
        {"type": "indicator", "nom": "FUEL", "fonction": "vehicle.fuel.main",
         "props": {"kind": "bar", "x": 2, "y": 0, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#81c784"}},
        {"type": "indicator", "nom": "BOOST RES", "fonction": "vehicle.fuel.boost",
         "props": {"kind": "bar", "x": 4, "y": 0, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#ffb74d"}},
        {"type": "indicator", "nom": "SORTIE", "fonction": "vehicle.power.output",
         "props": {"kind": "bar", "x": 0, "y": 1, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#ffb74d"}},
        {"type": "indicator", "nom": "CHAUD", "fonction": "vehicle.heat",
         "props": {"kind": "bar", "x": 2, "y": 1, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#e57373"}},
        {"type": "indicator", "nom": "MOTEURS", "fonction": "vehicle.power.engines",
         "props": {"kind": "bar", "x": 4, "y": 1, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#4fc3f7"}},
        {"type": "slider", "nom": "DES GAZ", "fonction": "vehicle.controls.throttle",
         "props": {"x": 0, "y": 2, "w": 4, "h": 1, "min": 0, "max": 100, "color": "#4fc3f7"}},
        {"type": "button", "nom": "BOOST", "fonction": "vehicle.actions.boost.toggle",
         "props": {"x": 4, "y": 2, "w": 2, "h": 1, "color": "#ffb74d"}},
        {"type": "button", "nom": "QUANTUM", "fonction": "vehicle.actions.quantum.start",
         "props": {"x": 0, "y": 3, "w": 3, "h": 1, "color": "#b39ddb"}},
        {"type": "button", "nom": "RECH. BOUCLIERS", "fonction": "vehicle.actions.shields.recharge",
         "props": {"x": 3, "y": 3, "w": 3, "h": 1, "color": "#4fc3f7"}},
    ]},
    "MFD Armement": {"elements": [
        {"type": "indicator", "nom": "LAS I", "fonction": "vehicle.weapons.ammo.laser1",
         "props": {"kind": "bar", "x": 0, "y": 0, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#e57373"}},
        {"type": "indicator", "nom": "LAS II", "fonction": "vehicle.weapons.ammo.laser2",
         "props": {"kind": "bar", "x": 2, "y": 0, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#e57373"}},
        {"type": "indicator", "nom": "MSL", "fonction": "vehicle.weapons.ammo.missile",
         "props": {"kind": "bar", "x": 4, "y": 0, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#ffb74d"}},
        {"type": "indicator", "nom": "BAL", "fonction": "vehicle.weapons.ammo.ballistic",
         "props": {"kind": "bar", "x": 0, "y": 1, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#81c784"}},
        {"type": "indicator", "nom": "WPN", "fonction": "vehicle.annunciators.wpn",
         "props": {"kind": "bool", "x": 2, "y": 1, "w": 2, "h": 1, "color": "#e57373"}},
        {"type": "indicator", "nom": "THR", "fonction": "vehicle.annunciators.thr",
         "props": {"kind": "bool", "x": 4, "y": 1, "w": 2, "h": 1, "color": "#4fc3f7"}},
        {"type": "button", "nom": "TIR", "fonction": "vehicle.actions.weapon.fire",
         "props": {"x": 0, "y": 2, "w": 3, "h": 1, "color": "#e57373"}},
        {"type": "button", "nom": "ARME +", "fonction": "vehicle.actions.weapon.cycle",
         "props": {"x": 3, "y": 2, "w": 3, "h": 1, "color": "#ffb74d"}},
    ]},
    "MFD Boucliers": {"elements": [
        {"type": "indicator", "nom": "AV", "fonction": "vehicle.shields.front",
         "props": {"kind": "bar", "x": 0, "y": 0, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#4fc3f7"}},
        {"type": "indicator", "nom": "AR", "fonction": "vehicle.shields.back",
         "props": {"kind": "bar", "x": 2, "y": 0, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#4fc3f7"}},
        {"type": "indicator", "nom": "GA", "fonction": "vehicle.shields.left",
         "props": {"kind": "bar", "x": 4, "y": 0, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#4fc3f7"}},
        {"type": "indicator", "nom": "DR", "fonction": "vehicle.shields.right",
         "props": {"kind": "bar", "x": 0, "y": 1, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#4fc3f7"}},
        {"type": "indicator", "nom": "HA", "fonction": "vehicle.shields.top",
         "props": {"kind": "bar", "x": 2, "y": 1, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#4fc3f7"}},
        {"type": "indicator", "nom": "BA", "fonction": "vehicle.shields.bottom",
         "props": {"kind": "bar", "x": 4, "y": 1, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#4fc3f7"}},
        {"type": "slider", "nom": "DISTRIB", "fonction": "vehicle.controls.shield_dist",
         "props": {"x": 0, "y": 2, "w": 4, "h": 1, "min": 0, "max": 100, "color": "#4fc3f7"}},
        {"type": "button", "nom": "RECH.", "fonction": "vehicle.actions.shields.recharge",
         "props": {"x": 4, "y": 2, "w": 2, "h": 1, "color": "#4fc3f7"}},
    ]},
    "MFD Alertes": {"elements": [
        {"type": "indicator", "nom": "TRAIN", "fonction": "vehicle.annunciators.gear",
         "props": {"kind": "bool", "x": 0, "y": 0, "w": 2, "h": 1, "color": "#4fc3f7"}},
        {"type": "indicator", "nom": "VTOL", "fonction": "vehicle.annunciators.vtol",
         "props": {"kind": "bool", "x": 2, "y": 0, "w": 2, "h": 1, "color": "#4fc3f7"}},
        {"type": "indicator", "nom": "BOOST", "fonction": "vehicle.annunciators.boost",
         "props": {"kind": "bool", "x": 4, "y": 0, "w": 2, "h": 1, "color": "#ffb74d"}},
        {"type": "indicator", "nom": "SOL", "fonction": "vehicle.annunciators.at_terrain",
         "props": {"kind": "bool", "x": 6, "y": 0, "w": 2, "h": 1, "color": "#81c784"}},
        {"type": "indicator", "nom": "PWR", "fonction": "vehicle.annunciators.pwr",
         "props": {"kind": "bool", "x": 0, "y": 1, "w": 2, "h": 1, "color": "#ffb74d"}},
        {"type": "indicator", "nom": "WPN", "fonction": "vehicle.annunciators.wpn",
         "props": {"kind": "bool", "x": 2, "y": 1, "w": 2, "h": 1, "color": "#e57373"}},
        {"type": "indicator", "nom": "THR", "fonction": "vehicle.annunciators.thr",
         "props": {"kind": "bool", "x": 4, "y": 1, "w": 2, "h": 1, "color": "#4fc3f7"}},
        {"type": "indicator", "nom": "FEUX", "fonction": "vehicle.annunciators.lights",
         "props": {"kind": "bool", "x": 6, "y": 1, "w": 2, "h": 1, "color": "#ffb74d"}},
    ]},
    "MFD Position": {"elements": [
        {"type": "indicator", "nom": "X", "fonction": "vehicle.position.x",
         "props": {"kind": "value", "x": 0, "y": 0, "w": 2, "h": 1, "unit": " m", "color": "#4fc3f7"}},
        {"type": "indicator", "nom": "Y", "fonction": "vehicle.position.y",
         "props": {"kind": "value", "x": 2, "y": 0, "w": 2, "h": 1, "unit": " m", "color": "#4fc3f7"}},
        {"type": "indicator", "nom": "Z", "fonction": "vehicle.position.z",
         "props": {"kind": "value", "x": 4, "y": 0, "w": 2, "h": 1, "unit": " m", "color": "#4fc3f7"}},
        {"type": "indicator", "nom": "CAP", "fonction": "vehicle.physics.heading",
         "props": {"kind": "value", "x": 0, "y": 1, "w": 2, "h": 1, "unit": "°", "color": "#ffb74d"}},
        {"type": "indicator", "nom": "VIT", "fonction": "vehicle.physics.speed",
         "props": {"kind": "value", "x": 2, "y": 1, "w": 2, "h": 1, "unit": " m/s", "color": "#4fc3f7"}},
        {"type": "indicator", "nom": "G", "fonction": "vehicle.physics.gforce",
         "props": {"kind": "value", "x": 4, "y": 1, "w": 2, "h": 1, "unit": " G", "color": "#ffb74d"}},
    ]},
    "MFD Vitalité": {"elements": [
        {"type": "indicator", "nom": "COQUE", "fonction": "vehicle.hull",
         "props": {"kind": "bar", "x": 0, "y": 0, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#81c784"}},
        {"type": "indicator", "nom": "SANTÉ", "fonction": "vehicle.health",
         "props": {"kind": "bar", "x": 2, "y": 0, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#81c784"}},
        {"type": "indicator", "nom": "PWR", "fonction": "vehicle.annunciators.pwr",
         "props": {"kind": "bool", "x": 0, "y": 1, "w": 2, "h": 1, "color": "#ffb74d"}},
        {"type": "indicator", "nom": "WPN", "fonction": "vehicle.annunciators.wpn",
         "props": {"kind": "bool", "x": 2, "y": 1, "w": 2, "h": 1, "color": "#e57373"}},
    ]},
    "MFD Configuration": {"elements": [
        {"type": "button", "nom": "MODE", "fonction": "vehicle.actions.mode.cycle",
         "props": {"x": 0, "y": 0, "w": 2, "h": 1, "color": "#4fc3f7"}},
        {"type": "button", "nom": "FEUX", "fonction": "vehicle.actions.lights.toggle",
         "props": {"x": 2, "y": 0, "w": 2, "h": 1, "color": "#ffb74d"}},
        {"type": "button", "nom": "TRAIN", "fonction": "vehicle.actions.gear.toggle",
         "props": {"x": 0, "y": 1, "w": 2, "h": 1, "color": "#4fc3f7"}},
        {"type": "button", "nom": "VTOL", "fonction": "vehicle.actions.vtol.toggle",
         "props": {"x": 2, "y": 1, "w": 2, "h": 1, "color": "#4fc3f7"}},
    ]},
    "MFD Système": {"elements": [
        {"type": "indicator", "nom": "SORTIE", "fonction": "vehicle.power.output",
         "props": {"kind": "bar", "x": 0, "y": 0, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#ffb74d"}},
        {"type": "indicator", "nom": "BOUCL.", "fonction": "vehicle.power.shields",
         "props": {"kind": "bar", "x": 2, "y": 0, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#4fc3f7"}},
        {"type": "indicator", "nom": "ARMES", "fonction": "vehicle.power.weapons",
         "props": {"kind": "bar", "x": 0, "y": 1, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#e57373"}},
        {"type": "indicator", "nom": "MOTEURS", "fonction": "vehicle.power.engines",
         "props": {"kind": "bar", "x": 2, "y": 1, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#4fc3f7"}},
        {"type": "indicator", "nom": "CHAUD", "fonction": "vehicle.heat",
         "props": {"kind": "bar", "x": 0, "y": 2, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#e57373"}},
        {"type": "indicator", "nom": "FUEL", "fonction": "vehicle.fuel.main",
         "props": {"kind": "bar", "x": 2, "y": 2, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#81c784"}},
    ]},
    "MFD À Pied": {"elements": [
        {"type": "indicator", "nom": "O2", "fonction": "suit.oxygen",
         "props": {"kind": "bar", "x": 0, "y": 0, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#4fc3f7"}},
        {"type": "indicator", "nom": "ÉNERGIE", "fonction": "suit.energy",
         "props": {"kind": "bar", "x": 2, "y": 0, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#b39ddb"}},
        {"type": "indicator", "nom": "HYDRO", "fonction": "suit.hydration",
         "props": {"kind": "bar", "x": 0, "y": 1, "w": 2, "h": 1, "min": 0, "max": 100, "color": "#81c784"}},
        {"type": "button", "nom": "VISIÈRE", "fonction": "vehicle.actions.visor.toggle",
         "props": {"x": 2, "y": 1, "w": 2, "h": 1, "color": "#4fc3f7"}},
    ]},
}

# --------------------------------------------------------------------------- #
# Bibliothèque d'éléments réutilisables (type + fonction par défaut + props)
# --------------------------------------------------------------------------- #
ELEMENTS = {
    "Afficheur vitesse": {"type": "indicator", "nom": "VITESSE",
                          "fonction": "vehicle.physics.speed",
                          "props": {"kind": "value", "unit": " m/s", "color": "#4fc3f7"}},
    "Afficheur altitude": {"type": "indicator", "nom": "ALT",
                           "fonction": "vehicle.physics.altitude",
                           "props": {"kind": "value", "unit": " m", "color": "#ffb74d"}},
    "Afficheur cap": {"type": "indicator", "nom": "HDG",
                      "fonction": "vehicle.physics.heading",
                      "props": {"kind": "value", "unit": "°", "color": "#ffb74d"}},
    "Jauge bouclier": {"type": "indicator", "nom": "BOUCLIER",
                       "fonction": "vehicle.shields.front",
                       "props": {"kind": "bar", "min": 0, "max": 100, "color": "#4fc3f7"}},
    "Jauge carburant": {"type": "indicator", "nom": "FUEL",
                        "fonction": "vehicle.fuel.main",
                        "props": {"kind": "bar", "min": 0, "max": 100, "color": "#81c784"}},
    "Voyant train": {"type": "indicator", "nom": "TRAIN",
                     "fonction": "vehicle.annunciators.gear",
                     "props": {"kind": "bool", "color": "#4fc3f7"}},
    "Voyant VTOL": {"type": "indicator", "nom": "VTOL",
                    "fonction": "vehicle.annunciators.vtol",
                    "props": {"kind": "bool", "color": "#4fc3f7"}},
    "Voyant boost": {"type": "indicator", "nom": "BOOST",
                     "fonction": "vehicle.annunciators.boost",
                     "props": {"kind": "bool", "color": "#ffb74d"}},
    "Slider des gaz": {"type": "slider", "nom": "DES GAZ",
                       "fonction": "vehicle.controls.throttle",
                       "props": {"min": 0, "max": 100, "color": "#4fc3f7"}},
    "Bouton boost": {"type": "button", "nom": "BOOST",
                     "fonction": "vehicle.actions.boost.toggle",
                     "props": {"color": "#ffb74d"}},
    "Bouton train": {"type": "button", "nom": "TRAINES",
                     "fonction": "vehicle.actions.gear.toggle",
                     "props": {"color": "#4fc3f7"}},
    "Bouton feux": {"type": "button", "nom": "PHARES",
                    "fonction": "vehicle.actions.lights.toggle",
                    "props": {"color": "#ffb74d"}},
    "Label config": {"type": "Label", "nom": "CONFIG", "fonction": "",
                     "props": {"color": "#9fb6c0"}},
}


# --------------------------------------------------------------------------- #
# Layouts : nom -> écrans (panneaux assignés) + rectangles (positions réelles)
# --------------------------------------------------------------------------- #
def _bande(position="haut", fleches="extrémités", onglets_nom=True, couleur="#35e0c8") -> dict:
    return {"position": position, "fleches": fleches,
            "onglets_nom": onglets_nom, "couleur": couleur}


def _rect(x, y, pouce, ratio, orientation, num_ecran, nom) -> dict:
    return {"x": x, "y": y, "pouce": pouce, "ratio": ratio,
            "orientation": orientation, "num_ecran": num_ecran, "nom": nom}


LAYOUTS = {
    "Cockpit 3 écrans": {
        "ecrans": [
            {"num": 1, "nom": "Poste de pilotage", "bande": _bande(couleur="#4fc3f7"),
             "panneaux": ["MFD Navigation", "MFD Puissance", "MFD Armement",
                          "MFD Boucliers", "MFD Alertes", "MFD Position",
                          "MFD Vitalité", "MFD Configuration", "MFD Système"]},
            {"num": 2, "nom": "Tablette", "bande": _bande(couleur="#4fc3f7"),
             "panneaux": ["MFD Boucliers", "MFD Alertes", "MFD Vitalité"]},
            {"num": 3, "nom": "Téléphone", "bande": _bande(couleur="#4fc3f7"),
             "panneaux": ["MFD Navigation", "MFD Puissance", "MFD Configuration"]},
        ],
        "rectangles": [
            _rect(20, 20, 27, "16:9", "paysage", 1, "Écran PC"),
            _rect(440, 20, 11, "4:3", "portrait", 2, "Tablette"),
            _rect(20, 340, 6.1, "9:20", "portrait", 3, "Téléphone"),
        ],
    },
    "MFD Vaisseau": {
        "ecrans": [
            {"num": 1, "nom": "Vol", "bande": _bande(couleur="#4fc3f7"),
             "panneaux": ["MFD Navigation", "MFD Puissance", "MFD Armement"]},
            {"num": 2, "nom": "Combat", "bande": _bande(couleur="#4fc3f7"),
             "panneaux": ["MFD Boucliers", "MFD Alertes", "MFD Position"]},
            {"num": 3, "nom": "Système", "bande": _bande(couleur="#4fc3f7"),
             "panneaux": ["MFD Système", "MFD Vitalité", "MFD Configuration"]},
        ],
        "rectangles": [
            _rect(20, 20, 27, "16:9", "paysage", 1, "Écran PC"),
            _rect(440, 20, 11, "4:3", "portrait", 2, "Tablette"),
        ],
    },
    "MFD À Pied": {
        "ecrans": [
            {"num": 1, "nom": "Combinaison", "bande": _bande(couleur="#81c784"),
             "panneaux": ["MFD À Pied", "MFD Alertes"]},
            {"num": 2, "nom": "Visière", "bande": _bande(couleur="#81c784"),
             "panneaux": ["MFD À Pied", "MFD Configuration"]},
        ],
        "rectangles": [
            _rect(20, 20, 27, "16:9", "paysage", 1, "Écran PC"),
            _rect(440, 20, 6.1, "9:20", "portrait", 2, "Téléphone"),
        ],
    },
    "Minimal": {
        "ecrans": [
            {"num": 1, "nom": "Principal", "bande": _bande(),
             "panneaux": ["MFD Navigation"]},
        ],
        "rectangles": [
            _rect(20, 20, 27, "16:9", "paysage", 1, "Écran PC"),
        ],
    },
}
# Rapport de fonctions — StarCommand Fork

Généré le 2026-12-08 09:59. 33 fonctions vérifiées.

| Domaine | Fonction | Surface | Présent | Fonctionnel | Preuve |
|---|---|---|---|---|---|
| inventaire | 4 layouts | données | oui | oui | Cockpit 3 écrans, MFD Vaisseau, MFD À Pied, Minimal |
| inventaire | 10 panneaux | données | oui | oui | MFD Alertes, MFD Armement, MFD Boucliers, MFD Configuration, MFD Navigation, MFD Position, MFD Puissance, MFD Système, MFD Vitalité, MFD À Pied |
| inventaire | 13 éléments bibliothèque | données | oui | oui | Afficheur altitude, Afficheur cap, Afficheur vitesse, Bouton boost, Bouton feux, Bouton train, Jauge bouclier, Jauge carburant, Label config, Slider des gaz, Voyant VTOL, Voyant boost, Voyant train |
| inventaire | 49 canaux de télémétrie | bridge | oui | oui | bridge.CHANNELS |
| inventaire | 13 commandes | bridge | oui | oui | bridge.COMMANDS |
| inventaire | routes HTTP | serveur | oui | oui | /api/deck /api/action /api/devices /api/actions /api/seedinfo /report |
| fonctionnalité | télémétrie : canaux du layout courant présents | /api/deck | oui | oui | 14 canaux servis, manquants : aucun |
| fonctionnalité | bridge : tous les canaux simulables sans le jeu | bridge.SimTelemetry | oui | oui | 49 canaux simulés, manquants : aucun |
| fonctionnalité | version + data_rev exposés | /api/deck | oui | oui | version=1.0.0 data_rev=2026-12-08b |
| fonctionnalité | commande vehicle.actions.boost.toggle | /api/action | oui | oui | journalisée |
| fonctionnalité | commande vehicle.actions.boost.off | /api/action | oui | oui | journalisée |
| fonctionnalité | commande vehicle.actions.shields.recharge | /api/action | oui | oui | journalisée |
| fonctionnalité | commande vehicle.actions.visor.toggle | /api/action | oui | oui | journalisée |
| fonctionnalité | commande vehicle.actions.gear.toggle | /api/action | oui | oui | journalisée |
| fonctionnalité | commande vehicle.actions.vtol.toggle | /api/action | oui | oui | journalisée |
| fonctionnalité | commande vehicle.actions.lights.toggle | /api/action | oui | oui | journalisée |
| fonctionnalité | commande vehicle.actions.throttle.set | /api/action | oui | oui | journalisée |
| fonctionnalité | commande vehicle.actions.shield_dist.set | /api/action | oui | oui | journalisée |
| fonctionnalité | commande vehicle.actions.weapon.cycle | /api/action | oui | oui | journalisée |
| fonctionnalité | commande vehicle.actions.weapon.fire | /api/action | oui | oui | journalisée |
| fonctionnalité | commande vehicle.actions.mode.cycle | /api/action | oui | oui | journalisée |
| fonctionnalité | commande vehicle.actions.quantum.start | /api/action | oui | oui | journalisée |
| fonctionnalité | commandes journalisées (13/13) | /api/actions | oui | oui | RECENT_ACTIONS via /api/actions |
| fonctionnalité | panneaux du deck bindés sur des canaux/commandes | /api/deck | oui | oui | 1 panneaux, hors-canal : aucun |
| fonctionnalité | layout « Cockpit 3 écrans » sélectionnable et servi | page principale + /api/deck | oui | oui | layout servi = Cockpit 3 écrans, écrans = 3 |
| fonctionnalité | layout « MFD Vaisseau » sélectionnable et servi | page principale + /api/deck | oui | oui | layout servi = MFD Vaisseau, écrans = 3 |
| fonctionnalité | layout « MFD À Pied » sélectionnable et servi | page principale + /api/deck | oui | oui | layout servi = MFD À Pied, écrans = 2 |
| fonctionnalité | layout « Minimal » sélectionnable et servi | page principale + /api/deck | oui | oui | layout servi = Minimal, écrans = 1 |
| utilisabilité | swipe : 1 écrans atteignables | page web | oui | oui | #1 Principal |
| utilisabilité | onglets de bande : tous les panneaux présents | page web | oui | oui | vus = ['MFD Navigation'] ; attendus = ['MFD Navigation'] |
| utilisabilité | clic sur tous les boutons visibles (4/4) | page web | oui | oui | chaque clic journalisé côté serveur |
| utilisabilité | nom d'appareil persisté | page web | oui | oui | localStorage = Audit Pixel |
| utilisabilité | harness Qt : tous les contrôles actionnés | app PC (harness) | oui | oui | RAPPORT-VALIDATION.md — 39 interactions avant/après |

**33 / 33 fonctions OK.**
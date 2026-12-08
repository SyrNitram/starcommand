# StarCommand Fork — build autonome

Fork **isolé** de StarCommand (assistant Star Citizen) : ne remplace ni
`starcommand/` (hôte Python) ni `starcommand-mockup/` (l'original). Cohabite en
parallèle : mutex/serveur d'instance dédiés, port par défaut **8091**
(l'original : 8090), données dans `%LOCALAPPDATA%\StarCommandFork`.

Les specs vivants sont dans `_Docs/01_Projets/003_StarCommand/` (non modifiées
par ce fork). Les décisions de développement sont consignées dans
[`docs-fork/JOURNAL.md`](docs-fork/JOURNAL.md) ; les captures de la boucle de
vision dans `docs-fork/screenshots/`.

## Fonctionnalités (v1.0.0)

- **Tray + instance unique** : page fermable sans fermer l'app, « démarrer en
  mode minimisé », icône d'état du service, menu *Ouvrir la page* / *Arrêter le
  service* (l'arrêt ferme la page mais laisse les designers ouverts).
- **Menu principal** : lien IP:port cliquable + vrai QR code, appareils détectés
  (n° écran éditable, icône disquette « enregistrer »), layout actif avec ses
  écrans et ratios.
- **Page paramètres** (⚙) : minimisé, port (Tester/Appliquer, port en cours
  affiché), layout par défaut, appareils connus (ratio, ✕ oublier), éditeurs.
- **Designers** layout / panneaux / éléments : un fichier JSON par layout,
  panneau, élément (dossier = source de vérité), preview zoomable + pan,
  rectangles à l'échelle des écrans, mode grille en vue séparée, navigation
  fonctionnelle, bande de navigation configurable ; le designer de panneau
  édite chaque instance (nom, type, **fonction par instance**, kind, unité,
  couleur, grille, min/max) et peut insérer un modèle de la bibliothèque.
- **Bridge écran ↔ jeu** (`bridge.py`) : télémétrie descendante (canaux →
  valeurs, backend simulé dérivable, adaptateur gRPC `sc.game.telemetry.v1`
  prévu) et actions montantes (`/api/action` avec fonction + valeur, journal,
  notification tray, adaptateur jeu prévu). Tous les afficheurs/voyants/jauges
  des surfaces sont bindés sur leur canal ; tous les boutons/sliders envoient
  leur fonction.
- **Page web compagnon (2e écran)** : le serveur HTTP local (port 8091) sert
  `web/deck.html` — un écran du layout à la fois (onglets), bande de
  navigation, grille du panneau avec télémétrie live, swipe tactile, actions
  renvoyées à l'app et notifiées dans le tray, identification d'appareil
  (nom + taille) renvoyée au menu PC.
- **Contenu par défaut** (`defaults.py`, dumpé en JSON par
  `tools/write_defaults.py`) : 10 panneaux MFD Star Citizen (Navigation,
  Puissance, Armement, Boucliers, Alertes, Position, Vitalité, Configuration,
  Système, À Pied), 13 éléments réutilisables, 4 layouts — l'app est utilisable
  d'office, extensible sans code.
- **Build onedir** : `build_exe.bat` (PyInstaller) embarque assets, web et les
  designs par défaut ; premier lancement : seed de `%LOCALAPPDATA%\StarCommandFork`.

Les exigences utilisateur qui gouvernent ce fork sont consignées dans
[`docs-fork/EXIGENCES.md`](docs-fork/EXIGENCES.md) (EX-1 … EX-9, avec statut
d'implémentation).

## Lancer

```bat
:: dev
.venv\Scripts\python app.py

:: build (dist\StarCommandFork\StarCommandFork.exe)
build_exe.bat
```

## Tests (boucle de vision)

```bat
.venv\Scripts\python tests\test_app.py --shots   # captures Qt -> docs-fork/screenshots/
.venv\Scripts\python tests\shoot_web.py          # captures de la page web (Playwright)
```

## Structure

```
starcommand-fork/
├── app.py            # l'app complète (tray, page, designers, serveur HTTP)
├── bridge.py         # bridge télémétrie/actions (source + sink + catalogue)
├── defaults.py       # contenu par défaut (panneaux/éléments/layouts SC)
├── web/deck.html     # page compagnon (téléphone / 2e écran)
├── layouts/ panels/ elements/   # designs JSON (source de vérité)
├── assets/           # icônes monochromes
├── tests/            # harness Qt + captures web
├── tools/            # write_defaults.py (dump du contenu par défaut)
├── docs-fork/        # journal + exigences + screenshots
└── build_exe.bat     # rebuild onedir
```

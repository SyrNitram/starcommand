# StarCommand Fork — build autonome

Fork **isolé** de StarCommand (assistant Star Citizen) : ne remplace ni
`starcommand/` (hôte Python) ni `starcommand-mockup/` (l'original). Cohabite en
parallèle : mutex/serveur d'instance dédiés, port par défaut **8091**
(l'original : 8090), données dans `%LOCALAPPDATA%\StarCommandFork`.

Les specs vivants sont dans `_Docs/01_Projets/003_StarCommand/` (non modifiées
par ce fork). Les décisions de développement sont consignées dans
[`docs-fork/JOURNAL.md`](docs-fork/JOURNAL.md) ; les captures de la boucle de
vision dans `docs-fork/screenshots/`.

## Fonctionnalités (état du fork)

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
  fonctionnelle, bande de navigation configurable.
- **Page web compagnon (2e écran)** : le serveur HTTP local (port 8091) sert
  `web/deck.html` — mosaïque de boutons/icônes par panneau, onglets, swipe
  tactile, actions renvoyées à l'app (`/api/action`) et notifiées dans le tray.
- **Build onedir** : `build_exe.bat` (PyInstaller) embarque assets, web et les
  designs par défaut ; premier lancement : seed de `%LOCALAPPDATA%\StarCommandFork`.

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
├── web/deck.html     # page compagnon (téléphone / 2e écran)
├── layouts/ panels/ elements/   # designs JSON (source de vérité)
├── assets/           # icônes monochromes
├── tests/            # harness Qt + captures web
├── docs-fork/        # journal des décisions + screenshots
└── build_exe.bat     # rebuild onedir
```
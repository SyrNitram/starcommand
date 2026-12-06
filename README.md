# StarCommand — mock-up (étape 1 : Allumage de l'app)

Mock-up **sans back-end** pour faire avancer le *user journey* et l'architecture
visuelle de l'app StarCommand. On avance **une étape à la fois**.

## Étape 1 — Allumage de l'app (implémentée)

Fidèle à la doc `docs/projets/StarCommand/Initialisation du projet/1-Intentions et idées.md` :

1. L'app démarre depuis **une icône unique** (raccourci bureau `StarCommand`).
2. Elle affiche **une page** (fenêtre) qui peut être **fermée sans fermer l'app**.
3. L'app reste présente dans la **zone de notification** (tray, bas-droite).
4. Réglage **« Démarrer en mode minimisé »** : au démarrage, ne pas afficher la
   page, rester seulement dans le tray.
5. L'**icône du tray** indique l'état d'allumage du service (actif = cyan + point
   vert, arrêté = gris).
6. Le **menu du tray** donne accès à l'app : *Ouvrir la page* + *Arrêter le
   service StarCommand*.
7. **Instance unique** : un 2e clic sur l'icône ouvre la fenêtre de l'instance
   déjà en cours (pas de 2e instance).

## Lancer

- **Icône unique** : double-cliquer `StarCommand` sur le bureau.
- Dev (sans recompiler) : `python app.py`

> Premier lancement du `.exe` : ~5-10 s (extraction du bundle onefile), puis rapide.

## Rebuild du `.exe`

```bat
build_exe.bat
```

## Structure

```
starcommand-mockup/
├── app.py                  # l'app (tray + page + réglages) — PySide6
├── gen_icons.py            # génère assets/icon_*.png (Pillow)
├── assets/                 # icônes (tray on/off, fenêtre)
├── dist/StarCommand.exe    # artefact lançable (l'icône unique)
├── build_exe.bat           # rebuild du .exe
└── config.json             # réglages (dev) — en .exe : %LOCALAPPDATA%\StarCommand\
```

## État du service (mock)

Pas de back-end : le « service » = l'app elle-même. *Arrêter le service* quitte
l'app (l'icône disparaît du tray). Le branchement réel remplacera ce mock par le
vrai service plus tard.


## Journal

- **v0.1 — Étape 1 (allumage)** : app tray PySide6, page fermable sans fermer
  l'app, réglage « démarrer en mode minimisé » (persisté), icône du tray
  indiquant l'état du service, menu tray (ouvrir la page / minimisé / arrêter le
  service), **instance unique** (mutex + serveur local Qt), packaging onedir
  (`build_exe.bat`) + raccourci bureau.


- **v0.2 — Étape 2 (menu principal)** : page de connexion rapide — lien
  IP+port (écrit + cliquable), **QR code réel**, liste des **appareils
  connectés** (temps réel, serveur web local + page téléphone « Connecté ✓ »),
  icône **⚙** ouvrant les paramètres (minimal, point 3).
- **v0.3 — Paramètres complets (point 3)** : fenêtre de paramètres réelle —
  Général (démarrage minimisé, port avec Tester/Appliquer), Layout (layout par
  défaut + éditeur), Appareils connus (nom, orientation, n° écran, oublier),
  PERSONALISATION (3 éditeurs).
- **v0.4 — Spec appliquée** : bouton ⏻ (arrêt avec confirmation), port
  configurable, layout actif affiché dans le menu principal, n° écran éditables.
- **vA.0.1 — Fixes UI (spec)** : pastille d'état à côté du titre, boutons à
  droite, version en sous-titre (schéma alpha A.0.x), carte CONNEXIONS, QR à
  côté du lien, spinboxes élargies, port en champ texte, carte PERSONALISATION.
- **vA.0.2 — Designer de layout (point 4A)** : première version du designer
  (liste écrans/panneaux + réglages + preview 2D déplaçable).
- **vA.0.3 — Designers layout/panneaux/éléments (4A/4B/4C)** : designer de
  layout réécrit selon la spec — bandeau haut (liste de layouts + Supprimer /
  Dupliquer / Enregistrer / Enregistrer sous + bouton dossier), gauche (liste
  écrans/panneaux avec + [choix parmi les panneaux existants] / dupliquer /
  supprimer, réglages de la bande [position, flèches, onglets, couleur] et des
  rectangles [taille, ratio, orientation, n° écran, nom]), droite (preview
  placée/grille + navigation fonctionnelle). Ajout des **designers de panneaux**
  (4B) et d'**éléments** (4C) — hiérarchie layout → écrans → panneaux →
  éléments → fonctions. Persistance JSON (layouts/panels/elements).
- **vA.0.4 — Fixes retour vA.0.3** : lien de connexion jaune/orange, bouton
  « ＋ connu » dans la liste des appareils détectés, preview (boutons
  + Rectangle / Recadrer / Mode dans la zone droite, mode grille fonctionnel,
  recadrage), persistance **un fichier par layout/panneau/élément**, arrêt du
  service ferme la fenêtre de paramètres, listes écrans/réglages redimensionnables
  et scrollables.
- **vA.0.5 — Retour vA.0.4 (spec + bugs)** : **paramètres dans la même fenêtre**
  que le menu principal (vue empilée, bouton ⚙ bascule menu/paramètres),
  **chargement des layouts/panneaux/éléments depuis le disque à l'ouverture**
  (le dossier est la source de vérité, seedé avec les valeurs par défaut si vide),
  **modèle d'enregistrement** (sélectionner un layout recharge sa version disque,
  Dupliquer copie la version disque, Enregistrer / Enregistrer sous figent la
  preview vers le disque), correction de la superposition de l'encart réglages,
  correction du bouton « + Rectangle », nuance orange/jaune ajoutée à la spec de
  style, ordre des boutons PERSONALISATION (layout, panel, élément).

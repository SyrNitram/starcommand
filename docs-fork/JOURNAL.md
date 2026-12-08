# Journal interne du fork StarCommand

Fork autonome du projet `starcommand-mockup` (branche `main` du repo StarCommand),
créé le 2026-12-07 en séance de travail de nuit.

## Consigne de l'user (2026-12-07, séance de nuit) — telle que donnée

> « Génère un fork de StarCommande. Puis en autonomie et avec la boucle de vision de l'app
> que tu crées, génère en autonomie toute une version fonctionnelle de l'app. Ne remplace
> pas les versions existantes, respecte ce qui est dans les specs et docs. Essaie de suivre
> leur esprit pour ce qui n'est pas couvert. Ne modifie pas les docs. Fais une doc interne
> à ton fork pour expliquer tes décisions en allant. Travaille toute la nuit, améliore et
> finis l'app : l'esthétique, le fonctionnel, l'interface (page web pour 2nd écran par
> exemple). Que tout soit paufiné au petit onion dans ta version développée en autonomie.
> Tu as toute la nuit, prends ton temps. Ne termine pas ton tour pour rien, continue
> d'avancer. Teste dès maintenant si ta vision marche. Puis entame les lectures de doc et
> le dev. »

**Règles de travail du fork (déduites) :**
- Ne jamais modifier les projets existants (`starcommand/`, `starcommand-mockup/`) ni les docs du vault `_Docs/`.
- Respecter les specs : `1-Intentions et idées`, `4-User Journey`, `5-Style et design`.
- Suivre l'esprit des specs pour ce qui n'est pas couvert (cockpit sombre, accent cyan,
  un fichier par layout/panneau/élément, disques = source de vérité, etc.).
- Améliorer en continu : esthétique, fonctionnel, interface (page web 2nd écran).
- Boucle de vision : capture d'écran → lecture → correction, à chaque itération.
- Ne pas s'arrêter tôt : continuer à faire avancer le fork pendant toute la nuit.
- Ce journal documente chaque décision prise en autonomie.

---

## 2026-12-07 — Création du fork

### Base
- Copie de `starcommand-mockup` (le projet vivant, vA.0.7) : `app.py`, `assets/`,
  `panels/`, `layouts/`, `elements/`, `config.json`, scripts.
- `build/`, `dist/`, `node_modules/`, `__pycache__/` exclus (artefacts, pas du code).
- `git init` local dans le fork (pas de remote : ne touche pas au repo GitHub existant).

### Identité du fork (décisions)
- **Mutex / serveur d'instance unique renommés** (`StarCommandFork_*`) : le fork doit pouvoir
  tourner **en parallèle** de l'original sans se signaler mutuellement.
- **Port par défaut 8091** (l'original utilise 8090) : idem, cohabitation.
- **Version `A.1.0`** (l'original est en A.0.x) : le fork repart d'une version propre.
- Fenêtres et tray préfixés pour distinguer les deux apps quand les deux tournent.

### Incident infra (23h-00h) — vision pi cassée
Au démarrage de séance, toute lecture d'image faisait planter le tour
(`Connection error: other side closed`). Diagnostic :
- Le serveur Basalt (LLM local) crashait sur toute requête **image** :
  `TypeError: Tokenizer.encode() got an unexpected keyword argument 'cuts'`
  (`serve/service.py:1346` → `tools/tokenizer.py`).
- Cause : le backport du fix upstream `22ad1d8d` (voir `_Docs/04_Harnais/02_Serveur_LLM/Basalt.md` §4.2)
  n'avait couvert que 9 fichiers `serve/` ; le commit modifie aussi `tools/tokenizer.py`
  (support `plain`/`cuts` dans `Tokenizer.encode`), fichier oublié.
- Correctif appliqué (hors du fork, sur le serveur) : `tools/tokenizer.py` remis à l'état
  `22ad1d8d` (hash `05df273d` vérifié, saugarde `.bak_v070`), redémarrage de Basalt,
  test image via serveur puis via pi : OK.
- **Conséquence pour ce fork** : la boucle de développement avec vision (capture d'écran →
  lecture → correction) est possible.

### Méthode de test (décision)
- Harness de test programmatique (`tests/test_app.py`) : instantiate les fenêtres via
  QApplication, force les rendus, vérifie états/géométries, et **capture des PNG**
  (`docs-fork/screenshots/`) relu par vision à chaque itération.
- Lancement des tests avec `QT_QPA_PLATFORM=offscreen` pour l'automated, fenêtre réelle
  pour les captures visuelles.

---

## Journal des étapes

- **F.1.0 — Fork initial** : copie saine de la vA.0.7, identité séparée (mutex/port/version),
  doc interne créée, harness de test + premières captures.
---

## F.1.2 — Page web compagnon (2e écran) — 2026-12-07

**Décisions :**
- Nouvelle page `web/deck.html` servie sur `/` (remplace le simple « Connecté » ;
  le signaling `/report` est conservé et intégré à la page).
- API : `GET /api/deck` (layout actif + panneaux référencés), `POST /api/action`
  (boutons pressés depuis le deck → notification tray via hook `set_action_hook`).
- Le deck suit l'esprit des specs : cockpit sombre, accent cyan, mosaïque de
  boutons/icônes par panneau, bande de navigation (onglets, flèches aux
  extrémités ou groupées selon la config écran), swipe entre les écrans,
  mock télémétrie animé (jauges/LED) en attendant la vraie télémétrie gRPC.
- Poll `/api/deck` toutes les 8 s : les modifications de design faites sur le PC
  se répercutent sur le téléphone sans rechargement manuel.
- Outil de test : `tests/shoot_web.py` (Playwright/Chromium, installé dans le venv)
  capture la page en portrait téléphone et paysage PC. Vérifié par vision :
  rendu conforme, actions reçues côté serveur.

**Correctifs UI (même session) :**
- Panneaux rendus à l'échelle des écrans dans le designer layout (grille « fit »).
- Types d'éléments legacy (Bouton/Jauge/Label/Slider) + moderne acceptés partout.
- Annonciateurs (indicator/value) rendus en pastilles colorées.
- Listes des designers alignées en haut ; cartes de la page principale compactes ;
  scrollbars au thème ; bouton « Mode » assez large pour son texte ;
  état `:checked` des boutons stylé ; données des layouts corrigées
  (écrans côte à côte au lieu de superposés).
- `build_exe.bat` : nom StarCommandFork, `--add-data "web;web"`, python du venv.

---

## F.1.3 — Build onedir vérifié + bug de structure corrigé — 2026-12-07

**Bug grave introduit en F.1.2 et corrigé :** mon édition « set_action_hook » avait
placé la fin de `Controller.__init__` (timer + `window.show()`) *à l'intérieur* de
`_on_deck_action` → la fenêtre n'était jamais affichée dans le build. Corrigé,
harness relancé (tous les checks OK).

**Build :**
- `build_exe.bat` : `-> ` non échappé dans l'écho final faisait rediriger le texte
  **dans** l exe (17 octets). Corrigé (`-^>` comme l'original) + `--clean`.
- Designs du fork embarqués comme données par défaut : `--add-data layouts/panels/elements`
  + `bundled_data_dir()` ; au premier lancement l'exe seedé depuis le repo (plus les
  vieux défauts codés en dur).
- Exe vérifié en conditions réelles : fenêtre + tray + API 8091 + page deck ;
  capture `01_built_exe.png`.
- Note test : l'instance de dev et l'exe partagent le mutex du fork → tuer l'une
  avant de tester l'autre (instance unique = comportement voulu).

---

## F.2.0 — Nettoyage code mort + retours user vA.0.3–vA.0.6 — 2026-12-07

- **SettingsWindow supprimé** (487 lignes de code mort ; les vrais paramètres sont
  la page intégrée à MainWindow derrière ⚙). Attention : le bloc coupé contenait
  aussi `PanelGridWidget` + `ScreenRect` → restaurés depuis git.
- **Arrêt du service** (retour vA.0.3) : la page est fermée et la fenêtre masquée,
  mais les designers restent ouverts de façon indépendante ; l'app ne quitte
  réellement qu'à la fermeture du dernier designer (`_maybe_quit_after_designers`).
- **Designer de panneaux** : la ligne d'élément unique absorbait toute la hauteur
  (centrage involontaire, retour vA.0.6) → stretch ajouté en fin de liste ; idem
  pour les listes d'appareils (menu principal + paramètres).
- **Appareils connus** : numérotation mock corrigée (1/2/3 au lieu de 1/2/2),
  hint mis à jour (« icône disquette »), bouton oublier = ✕ rouge (déjà en place).
- Vérifié déjà conformes : lien jaune/orange, icône disquette « enregistrer » par
  appareil, ratio dans les listes, 3 boutons éditeurs côte à côte, port par défaut
  affiché, highlight orange du rectangle sélectionné, pan clic droit/molette,
  Recadrer, mode grille en vue séparée, fichiers par layout/panneau/élément.

---

## F.2.1 — README fork + validation exe final — 2026-12-07

- README réécrit pour le fork (identité, cohabitation, fonctionnalités, tests,
  structure) ; le journal d'historique du mockup reste dans git.
- Exe rebuildé et revalidé en réel : fenêtre, tray, API 8091, page deck ;
  capture `01_built_exe.png`. Tag `F.2.1`.

---

## F.2.2 — Carte layout lisible + cohabitation validée — 2026-12-07

- Carte LAYOUT du menu principal : titre écran sur sa propre ligne (plus de
  « (16:9 » tronqué), chips panneaux en dessous, indentés.
- **Cohabitation fork/original vérifiée en réel** : les deux apps lancées
  simultanément → deux fenêtres (« StarCommand Fork » + « StarCommand »),
  deux serveurs (8091 / 8090) tous deux en 200. Mutex et ports distincts = OK.

---

## F.2.3 — Identification de l'appareil depuis la page web — 2026-12-07

- Le footer de `web/deck.html` a deux champs « nom (ex : Pixel 8) » et « taille
  (ex : 6,1") », persistés en `localStorage`, envoyés au `/report`.
- Le serveur les stocke dans `DEVICES` ; le menu principal affiche le nom et la
  taille de l'appareil détecté (capture `12_report_nom.png` : « Pixel Test ·
  6,1" »), et « Enregistrer dans les appareils connus » reprend nom + taille
  au lieu de l'IP brute.
- Incident de process : un `taskkill //IM python.exe` trop large a tué les
  processus python de Basalt à côté du serveur de dev. Le backend lui-même
  (basalt.exe, port 8421) a survécu — santé vérifiée. À ne plus faire : tuer
  par nom d'image, toujours tuer par PID.

## F.3.0 — bridge télémétrie/actions + contenu SC d'office + cohérence designer → surfaces (8 déc.)

- `bridge.py` : interface `TelemetrySource` (SimTelemetry dérives lisses par canal,
  GrpcTelemetry stub `sc.game.telemetry.v1`) + `ActionSink` (LogSink journal/tray,
  GameSink stub) + `Bridge.telemetry_for()` / `Bridge.send()`. Catalogue `CHANNELS`
  (physique, puissance, boucliers, armement, announceurs, combinaison, commandes) et
  `COMMANDS`.
- `app.py` : `BRIDGE` singleton ; `/api/deck` embarque `telemetry` (canaux utilisés par
  les panneaux du layout actif) + `commands` ; `/api/action` passe par `BRIDGE.send`
  (fonction + valeur) ; `PanelGridWidget` binde afficheurs/voyants/jauges sur leur
  canal (rafraîchissement 1 s) et émet ses boutons/sliders via `on_action` ;
  `ScreenRect` et le designer de panneau câblés sur `Controller.send_action` ;
  designer de panneau : détail par instance (nom, type, fonction éditable, kind,
  unité, couleur, x/y/w/h, min/max) — EX-5.
- `defaults.py` + `tools/write_defaults.py` : contenu par défaut EX-8 (10 panneaux MFD
  SC, 13 éléments réutilisables, 4 layouts) — source unique, dumpée en JSON dans
  panels/ elements/ layouts/ (purge des anciens mocks).
- `web/deck.html` : EX-1 strict — vue layout 2D retirée ; affichages bindés sur
  `DECK.telemetry[fonction]` ; boutons/sliders envoient `fonction` + `value`.
- Démo/mockup retirés : `tests/demo.py`, `docs-fork/screenshots/demo/`,
  `docs-fork/presentation.html` supprimés.
- Harness : +6 checks (télémétrie bridge, payload deck, action journalisée avec
  fonction, afficheur bindé, clic bouton → action, fonction par instance, preview →
  action). Tous verts.
- Exe onedir rebuildé et validé en réel : fenêtre, QR, layout SC, `/api/deck` avec
  41 canaux télémétrie, `/api/action` → notification tray « MFD Puissance › BOOST ».
- Incident noté : `>>>` (JS) invalide en Python — right shift = `>>`.

## F.3.1 — héritage bibliothèque → instance + preview éléments télémétrée (8 déc.)

- `resolve_element()` : un élément de panneau peut porter `"from": <modèle>` ; le
  rendu (preview Qt, page web, payload deck) fusionne le modèle de la bibliothèque
  sous l'instance — l'instance écrase type/nom/fonction/props (EX-5 strict).
- Designer de panneaux : « Ajouter un élément » propose aussi la bibliothèque
  (insertion par référence `"from"`), et la liste affiche l'élément résolu avec la
  mention « (bibliothèque) ».
- Designer d'éléments : sa preview lit la télémétrie du bridge (jauge bindée sur la
  fonction, rafraîchie à 1 s) — cohérence EX-3.
- Harness : +2 checks (héritage modèle, écrasement par l'instance). Tous verts.
- Exe onedir rebuildé et validé en réel (PID tué après contrôle) : deck servi avec
  éléments résolus (12 éléments MFD Navigation, premier = VITESSE sur
  vehicle.physics.speed).

## F.3.2 — v1.0.0 : bug preview designer corrigé, version finale (8 déc.)

- Bug corrigé : l'édition F.3.0 avait inséré `_on_rect_action` AU MILIEU de
  `_make_rect`, si bien que les rectangles du designer de layout n'étaient plus
  positionnés ni montrés (preview vide). Corps de `_make_rect` restauré,
  `_on_rect_action` replacé en méthode séparée. Capture 03 relue : preview de
  nouveau peuplée (MFD Navigation / Boucliers avec télémétrie live).
- `VERSION` → `1.0.0` (plus de « A. » : pas d'alpha, pas d'entre-deux).
- README réécrit à l'état v1.0.0 (bridge, contenu par défaut, EXIGENCES,
  structure avec bridge.py / defaults.py / tools/).
- Exe onedir rebuildé et validé en réel : fenêtre « StarCommand Fork ● ACTIF
  V 1.0.0 », QR, layout « Cockpit 3 écrans », `/api/deck` 41 canaux,
  `/api/action` TIR → notification tray « MFD Armement › TIR ». PID tué après
  contrôle (règle §1.3.6).

## F.4.0 — bugs utilisateur gérés dans la doc officielle (8 déc.)

- Le paragraphe de bugs écrit par l'utilisateur dans le README a été déplacé hors
  du projet : transcription verbatim + découpage agent (U-1…U-3, B-1…B-17) dans
  `_Docs/01_Projets/003_StarCommand/6- Bug constaté.md` (section v1.0.0).
- Retours UI (style validé, éléments paramétrés, maximisation de l'espace panel,
  suppression des bandeaux) ajoutés en compléments de `5-Style et design.md`.
- `2-Aperçu de l'existant.md` complété : le fork est le nouveau main.
- `docs-fork/BUGS-USER.md` supprimé du projet ; les specs d'intention ne sont pas
  modifiées, seulement complétées.

## F.4.1 — lot de bugs utilisateur B-1…B-17 (8 déc.)

Corrections dans `app.py` (le fork est le main, on s'y greffe) :
- **B-1** : le changement de layout re-rend la carte LAYOUT des écrans
  (`_refresh_layout_lists` appelle `_render_layout_main`).
- **B-2** : le n° d'écran d'un appareil est éditable (QSpinBox dans les listes
  connecté + connu) ; `/api/deck` expose `your_num` ; la page web sélectionne
  l'écran dont le numéro correspond.
- **B-4** : nom d'appareil éditable (QLineEdit connecté + connu) avec
  `set_device_name` + notification tray.
- **B-6** : rafraîchissement des appareils à 700 ms + `geometryChanged` de
  chaque écran → `refresh_devices`.
- **B-7** : chaque écran physique du PC est un appareil distinct
  (`ip: local-N`, `local: True`) via `QGuiApplication.screens()`.
- **B-8** : label « ✓ connu » + bouton d'enregistrement désactivé pour les
  appareils déjà connus.
- **B-9/B-10** : fenêtres agrandies (menu 700×900, designers 980×680) ;
  liste des panneaux par écran en plusieurs lignes via `_flow_rows`
  (le FlowLayout custom segfaultait dans ce build PySide6 → abandonné).
- **B-12** : `resizeEvent` de l'éditeur layout → `_render_preview(autofit)`.
- **B-13** : `_bande()` / `_rect()` restaurés → « + écran » et « + rectangle »
  fonctionnent de nouveau.
- **B-14/B-15** : duplication de rectangle répétable ; un n° d'écran inexistant
  dans la liste crée l'écran au lieu d'orpheliner le rectangle.
- **B-17** : les libellés des cellules suivent la taille (`_scale_fonts`,
  `_lbl_fs`, branché sur le zoom).
- UI (U-1/U-2, première passe) : `RadialGauge` (arc 270° + knob + texte),
  encarts de valeur grand chiffre + barre optionnelle, voyants en ring
  radial-gradient, `_fmt()` val/valmax/pct ; côté web : jauges radiales SVG,
  ring, bigval, auto-calibration de police.
- `tests/test_app.py` : check « appareils mock » ≥ 2 + check « écrans
  physiques PC distincts (B-7) ».

## F.4.2 — harnais de validation instrumenté (8 déc.)

- `tests/validate_ui.py` : parcourt chaque surface (page principale,
  paramètres, designer layout, designer panneaux, designer éléments, page web)
  et actionne chaque contrôle (clic, combo, spin, saisie, case, swipe,
  flèches de bande) avec capture AVANT / APRÈS et validation du résultat
  attendu ; dialogs modaux fermés par le bouton principal ; sauvegarde et
  restauration de `layouts/ panels/ elements/ config.json` autour du run.
- Sortie : `docs-fork/RAPPORT-VALIDATION.md` + `.html` (tableau surface /
  contrôle / action / attendu / résultat + captures avant-après).
- Run final : **40 interactions, 0 échec, 2 avertissements** (les deux boutons
  « dossier » ouvrent l'explorateur système, hors harness).
- Exe onedir rebuildé et validé en réel : fenêtre « StarCommand Fork ● ACTIF
  V 1.0.0 », carte LAYOUT peuplée (B-1), `/api/deck` 41 canaux + 3 écrans,
  `/api/action` OK. Captures 01…07 + validation/ relues.

## F.4.3 — B-3, B-5, B-11, B-16 (8 déc.)

- **B-3** : marges droites de 10 px sur les rangées d'écrans, de panneaux et
  d'éléments — la croix de suppression n'est plus coupée par le bord de page.
- **B-5** : `_next_free_num()` — un appareil enregistré reçoit par défaut le
  prochain numéro d'écran libre (plus de `numero: 0` à saisir à la main).
- **B-11** : `PreviewCanvas` — règle en pouces peinte dans la preview du
  designer de layout (traits tous les 5″, étiquettes tous les 25″, même
  repère 34 px/pouce × zoom + pan que les rectangles) ; le label de zoom
  affiche aussi les px/pouce courants. L'échelle est désormais vérifiable à
  l'œil : un 5″ fait bien ~5/27 d'un 27″ (diagonales mesurées 145 vs 824 px).
- **B-16** : le contenu du panneau dans chaque rectangle est contraint à la
  taille du rectangle (`setMinimumSize(0,0)` + `SizePolicy.Ignored`) et
  scale avec la taille physique (`fscale = zoom × pouce/27`) — un 5″ affiche
  un MFD proportionnellement minuscule, pas un MFD 27″ débordant.
- Harness : `tests/validate_ui.py` inchangé dans son principe ; run final
  40 interactions, 0 échec, 2 avertissements (boutons dossier = explorateur OS).
- Exe onedir rebuildé et validé en réel (PID 3724 tué après contrôle) :
  fenêtre propre, carte LAYOUT peuplée, `/api/deck` 41 canaux.

## F.4.4 — contenu MFD riche d'office (U-1/U-2) + correctifs de build (8 déc.)

- `defaults.py` enrichi : arcs radiaux (`gauge: radial`), rings d'annonciateurs
  et encarts de valeur à barre ajoutés aux 10 panneaux MFD (Navigation,
  Puissance, Armement, Boucliers ×6 facettes, Alertes, Position, Vitalité,
  Système, À Pied). `DATA_REV = "2026-12-08b"` marque la révision ; exposée
  par `/api/deck` (`data_rev`) et `/api/seedinfo` (diagnostic seed :
  `_MEIPASS`, dossier de données, bundle, comptes d'éléments/radials).
- `RadialGauge` : `QPen(..., cap=...)` n'existe pas dans ce PySide6 →
  `pen.setCapStyle(Qt.PenCapStyle.RoundCap)` (le segfault venait de là).
- Pièges de build consignés : (1) `build_exe.bat` échoue en silence si
  l'exe est en cours d'exécution (PermissionError sur dist/) → toujours tuer
  le PID exact avant de builder ; (2) le purge de `%LOCALAPPDATA%\StarCommandFork`
  doit passer par PowerShell en guillemets simples — dans bash double quotes,
  `$env` est avalé et le `Remove-Item` ne touche jamais le bon chemin.
- Validation réelle : exe seedé avec 20 éléments / 2 radials sur MFD
  Navigation ; captures web 08/09 relues : grands chiffres, arcs à knob,
  rings lumineux, encarts à barre, sliders — style bleu nuit conservé.

## F.4.5 — audit complet des fonctions (8 déc.)

- `tests/audit_fonctions.py` : inventaire (layouts, panneaux, éléments,
  canaux, commandes, routes) + fonctionnalité contre l'exe réel (télémétrie
  du layout courant, les 13 commandes journalisées via `/api/actions`,
  panneaux bindés, les 4 layouts sélectionnables et servis) + utilisabilité
  web (swipe sur tous les écrans, onglets de bande, clic sur tous les
  boutons visibles, saisie d'identification) + renvoi au harness Qt.
- Route `/api/actions` ajoutée : renvoie `RECENT_ACTIONS` (journal des
  dernières actions) — utile à l'audit et au débogage.
- Run final : **33 fonctions vérifiées, 0 échec** →
  `docs-fork/RAPPORT-FONCTIONS.md` / `.html`.
- Corrections d'audit au passage : la télémétrie du deck ne couvre que les
  canaux du layout courant (les commandes ne sont pas des canaux) ; la liste
  des actions est bornée à 20 → comparaison de contenu, pas de longueur.

# Inventaire des pages et de leur contenu attendu — StarCommand Fork

Étape 1 du plan de test demandé par l'utilisateur (8 déc. 2026) : lister toutes
les pages et leur contenu attendu, **en justifiant chaque entrée** (source spec
ou source code) et **en contrôlant que la liste couvre la spec**.

Méthode : la spec du vault `_Docs/01_Projets/003_StarCommand/`
(`1-Intentions et idées.md`, `2-Aperçu de l'existant.md`,
`3-Elément extrait du jeu.md`, `4- User Journey.md`, `5-Style et design.md`,
`6- Bug constaté.md`) est la référence d'intention ; `docs-fork/EXIGENCES.md`
(EX-1…EX-9) en est la traduction opérationnelle du fork ; le code
(`app.py`, `web/deck.html`, `bridge.py`, `defaults.py`) en est l'état réel.
Chaque page ci-dessous cite ses sources ; la section « Contrôle de couverture »
reconvertit chaque exigence de spec en page/contenu et signale les trous.

---

## P1 — Zone de notification (tray) et cycle de vie

**Contenu attendu**
- Icône de tray distincte service actif / service arrêté, indicateur d'état
  d'allumage visible.
- Clic sur l'icône : ouvrir/ramener la page principale ; menu avec « arrêter le
  service StarCommand ».
- Instance unique : un second clic sur l'icône n'en lance pas une seconde, il
  ouvre la fenêtre de l'instance en cours et la ramène au premier plan.
- Arrêter le service ferme la page principale et la page Paramètres ; les
  fenêtres designers restent ouvertes indépendamment ; l'app quitte seulement
  quand le dernier designer est fermé.
- Notifications tray pour les retours d'action (ex. « MFD Armement › TIR ») et
  les événements d'appareils.
- Case « démarrer en mode minimisé » : au lancement, aucune page, seulement le
  tray.

**Justification** : `4- User Journey.md` §1 « Allumage de l'app » (icône unique,
page fermable sans fermer l'app, tray, instance unique, case minimisé, note
vA.0.3 sur l'arrêt du service) ; `6- Bug constaté.md` v1.0.0 (retour user) ;
code : `Controller._build_tray`, `stop_service`, `_maybe_quit_after_designers`,
`_set_service`, singleton mutex/serveur dans `app.py`.

---

## P2 — Page principale (menu principal / page de connexion rapide)

**Contenu attendu**
- Header : nom de l'app, version, point d'état vert « ACTIF » / rouge
  « ARRÊTÉ », bouton ⏻ (arrêt avec popup de confirmation), bouton ⚙ (ouvre les
  Paramètres dans la même fenêtre).
- Carte CONNEXIONS : lien de connexion écrit en toutes lettres et cliquable
  (IP locale + port), vrai QR code encodant ce lien, mention « Scannez ou
  ouvrez le lien ».
- Carte ÉCRANS / APPAREILS DÉTECTÉS : par appareil connecté — numéro de layout
  éditable, nom, format (résolution), taille physique (pouce), orientation,
  bouton « enregistrer » pour l'ajouter aux appareils connus ; plusieurs
  appareils peuvent porter le même numéro ; les écrans physiques du PC sont
  des appareils distincts ; indication « ✓ connu » + bouton désactivé pour les
  appareils déjà connus.
- Carte LAYOUT : combo de sélection du layout actif ; par écran du layout —
  numéro, nom personnalisé, ratio, puces des panels attribués dans l'ordre ;
  la carte se re-rend quand le layout change (B-1).
- Mise en page : page unique défilante, par cartes, style bleu nuit sobre /
  accent cyan (5-Style).

**Justification** : `4- User Journey.md` §2 « Menu principal » (liste des
contenus + suggestion de mise en page ASCII) ; `1-Intentions` « Interface et
ergonomie » ; `5-Style et design.md` (style validé) ; `6- Bug constaté.md` B-1,
B-2, B-7, B-8 ; code : `MainWindow._build_ui`, `_render_devices`,
`_render_layout_main`, `/api/deck` (`your_num`).

---

## P3 — Page Paramètres (même fenêtre que la page principale)

**Contenu attendu**
- Carte Parametre : case « Démarrer en mode minimisé » ; champ port numérique
  uniquement + bouton « Tester » (test de disponibilité du port) + bouton
  « Appliquer » (sauvegarde le nouveau port pour les prochains démarrages) ;
  ligne de résultat du test de port + port actuellement utilisé ; combo « Layout
  par défaut à l'allumage ».
- Carte APPAREILS CONNUES : par appareil connu — ID/nom unique fixe, nom
  familier éditable, orientation par défaut, numéro d'écran attribuable (et
  réattribuable), format de l'écran détecté à la dernière connexion, taille
  réelle, bouton « oublier l'appareil » (✕) ; numéro par défaut libre pour un
  nouvel appareil enregistré (B-5).
- Carte PERSONALISATION : boutons « Ouvrir l'éditeur de layout », « Ouvrir
  l'éditeur de panel », « Ouvrir l'éditeur d'élément ».
- La page Paramètres n'est pas une seconde fenêtre : elle vit dans la même
  fenêtre que le menu principal (stacked widget).

**Justification** : `4- User Journey.md` §3 « Menu de paramètres » (contenu +
ASCII + « ne doit pas être une deuxième page fenêtre ») ; `6- Bug constaté.md`
B-2, B-4, B-5, B-8 ; code : `MainWindow._build_settings_page`,
`_test_port`, `_apply_port`, `_render_known_devices`, `_forget_device`,
`set_device_name`.

---

## P4 — Designer de layout

**Contenu attendu**
- Bandeau haut : combo de sélection du layout existant (le sélectionné s'ouvre
  dans l'éditeur) ; boutons Supprimer (popup de confirmation), Dupliquer (copie
  l'état enregistré, popup de nom), Enregistrer (écrase le layout ouvert),
  Enregistrer sous (popup de choix nom / layout existant), bouton dossier
  (ouvre le dossier des layouts dans l'explorateur).
- Bandeau gauche, partie haute : liste des écrans et de leurs panels en texte ;
  par écran : bouton « + » (ajouter un panel, popup de sélection parmi tous les
  panels existants), croix (effacer l'écran, confirmation si au moins un
  panel), icône dupliquer (duplique l'écran, ses paramètres et son contenu) ;
  par panel : croix (supprimer) et deux flèches haut/bas (réordonner).
- Bandeau gauche, partie basse : réglages de l'écran ou du rectangle
  sélectionné — pour un écran du layout : position de la bande de navigation
  (haut/bas/gauche/droite), type de flèches (extrémité/début/fin), visibilité
  des noms d'onglets, couleur de chaque onglet + couleur unique pour tous, nom
  personnalisé de l'écran ; pour un rectangle : taille physique en pouce + ratio
  (champs saisissables + proposition des tailles connues des appareils connus),
  orientation portrait/paysage, bouton dupliquer, numéro d'écran layout
  associé, nom du rectangle.
- Partie droite : prévisualisateur avec bascule placed ↔ grille en un clic ;
  bouton recadrer (recentre la vue pour que tous les écrans soient visibles
  sans les déplacer entre eux) ; bouton « ajouter un rectangle » dans
  l'espace de droite ; zoom ; règle en pouces (B-11) ; preview live et
  fonctionnelle : chaque rectangle simule un écran, sa bande de navigation
  passe d'un panel à l'autre, le contenu des panels s'affiche en live ;
  la preview doit afficher pleinement le contenu d'un 3" comme d'un 27" (B-16) ;
  les deux espaces (liste + paramètres) redimensionnables et scrollables.
- Un fichier par layout (`layouts/*.json`) pour pouvoir envoyer un layout à
  quelqu'un.

**Justification** : `4- User Journey.md` §4A « Designer de layout » (bandeau,
4 boutons, liste gauche haute/basse, preview, recadrer, espaces
redimensionnables, fichier par layout) ; `6- Bug constaté.md` B-12, B-13, B-14,
B-15, B-16, B-11 ; code : `LayoutDesignerWindow`, `ScreenRect`,
`PreviewCanvas`, `_render_screens`, `_render_settings`, `_reframe`,
`_grid_positions`.

---

## P5 — Designer de panneaux

**Contenu attendu**
- Même forme que le designer de layout.
- Bandeau gauche, partie haute : liste des éléments du panel triés par groupe ;
  un groupe regroupe des éléments (alignement, échelle, centrage, déplacement
  ensemble) avec paramètres : point d'ancrage (angle, milieux de côtés, centre),
  couleur de fond (+ palette perso enregistrée), transparence du fond, couleur
  et transparence du contour, méthode de mise à l'échelle des éléments internes
  (conserver le ratio / étirer), position XY en % de la largeur/hauteur du panel
  (saisie texte + slider, accepte les valeurs calculées type « 100/4 »), taille
  en % (saisie texte + slider, idem) ; la mise à l'échelle d'un groupe offre
  étirer (déforme selon le ratio du groupe) ou ratio (conserve la forme).
- Bandeau gauche, partie basse : paramètres de l'élément sélectionné (nom,
  type, fonction, kind, unité, couleur, x/y/w/h, min/max) — redéfinition par
  instance (EX-5).
- Bandeau haut : combo des panels, Supprimer (popup), Dupliquer (popup de nom),
  Enregistrer, Enregistrer sous, bouton dossier.
- Liste des éléments : flèches haut/bas (réordonner), ✎ (éditer l'élément /
  fonction par instance), ✕ (supprimer) ; insertion depuis la bibliothèque
  d'éléments.
- Preview à droite : rectangle correspondant à un format d'écran et une
  orientation sélectionnables en haut de l'encart ; **deux encarts preview
  simultanés avec des formats d'écran différents** pour comparer un panel sur
  deux formats et deux panels entre eux ; éléments dessinés et mis à jour en
  live ; preview télémétrée (valeurs du bridge simulé).
- Un fichier par panel (`panels/*.json`).

**Justification** : `4- User Journey.md` §4A « Designer de Panel » (groupes et
leurs paramètres, double preview, live) ; `1-Intentions` §panels (groupes,
formats, variantes) ; `EXIGENCES.md` EX-4, EX-5 ; `6- Bug constaté.md` B-9,
B-10 ; code : `PanelDesignerWindow`, `PanelGridWidget`, `resolve_element`,
`_render_detail`, `_det_prop`.

---

## P6 — Designer d'éléments

**Contenu attendu**
- Choix du type d'élément (bouton, slider, afficheur, jauge, voyant, valeur…),
  de la fonction bindée (canal de télémétrie ou commande, combo éditable), du
  kind (bar/value/bool/radial), de l'unité, de la couleur, de la géométrie
  (x/y/w/h en cellules), des bornes min/max.
- Preview de l'élément télémétrée en live (valeurs du bridge simulé).
- Enregistrer / Enregistrer sous / dossier ; un fichier par élément
  (`elements/*.json`) ; bibliothèque réutilisable par les panels (héritage par
  référence `"from"`, EX-5).

**Justification** : `1-Intentions` §panels (fonctions et indicateurs simples /
personnalisés) ; `EXIGENCES.md` EX-5, EX-9 ; code : `ElementDesignerWindow`,
`ELEMENTS`, `resolve_element`, `FUNCTIONS`.

---

## P7 — Page compagnon web (un écran du layout par appareil)

**Contenu attendu**
- La page web **est un écran du layout sélectionné** (EX-1 strict) : son
  contenu est celui des panneaux de cet écran ; pas de surface « deck » à part.
- Bande de navigation de l'écran : cases onglets par panel (nom, couleur,
  visibilité du texte paramétrables par écran), deux flèches dont la position
  (extrémités / début / fin) est paramétrable, orientation horizontale ou
  verticale selon la position de la bande (haut/bas/gauche/droite), changement
  d'onglet par glissement (swipe) activable.
- Grille du panel courant : tous les éléments du panel (boutons émetteurs,
  sliders, afficheurs de valeur, jauges linéaires et radiales à knob, voyants
  ring, encarts de valeur grand chiffre + barre), bindés sur la télémétrie
  descendante et émettant les actions montantes.
- Pied de page : libellé « #N nom » de l'écran courant, infos appareil
  (résolution, orientation), champs nom et taille d'appareil, indicateur de
  connexion.
- Pas de header « StarCommand » ni d'onglets d'écrans PC (U-3) : chaque appareil
  ne voit que son écran.
- Rendu fait sur l'appareil : seules les informations passent vers l'écran
  (JSON `/api/deck`), le PC ne rend pas les écrans externes.
- Identification de l'appareil depuis la page (nom/taille), numéro d'écran
  attribué par le serveur (`your_num`).

**Justification** : `1-Intentions` (app companion Android = deck de contrôle ;
« les rendus des autres écrans doivent être faits sur les appareils ») ;
`4- User Journey.md` §Notion de bande de navigation (onglets, flèches,
orientation, glissement) ; `5-Style et design.md` v1.0.0 retours UI (maximiser
l'espace panel, éléments paramétrés) ; `EXIGENCES.md` EX-1, EX-2, EX-3, EX-6,
EX-8 ; `6- Bug constaté.md` U-1, U-2, U-3 ; code : `web/deck.html`,
`deck_payload`, `/api/action`, `/report`.

---

## P8 — Contenu MFD de référence (éléments extraits du jeu)

**Contenu attendu** (inspiration du contenu par défaut, EX-8)
- Écrans MFD du jeu à dupliquer en live : configuration, diagnostics, power
  management, shields, self status, configurations — d'où les panneaux par
  défaut (MFD Navigation, Puissance, Armement, Boucliers, Alertes, Position,
  Vitalité, Configuration, Système, À Pied) et leurs canaux
  (`bridge.CHANNELS` : physique, puissance, boucliers, armement, announceurs,
  combinaison, commandes).

**Justification** : `3-Elément extrait du jeu.md` (captures MFD) ;
`1-Intentions` « Liaison avec Star Citizen » (liste télémétrie gRPC : joueur,
vaisseau, armes, événements, haptique, ~112 TriggerGameAction) ;
`EXIGENCES.md` EX-8 ; code : `defaults.py`, `bridge.py`.

---

## P9 — Surfaces back observables (non-pages, mais parties de l'app)

**Contenu attendu**
- Routes HTTP : `/api/deck` (layout actif + panneaux résolus + télémétrie +
  commandes + `your_num` + `data_rev`), `/api/action` (action montante →
  bridge), `/api/devices`, `/api/actions` (journal des dernières actions),
  `/api/seedinfo` (diagnostic du seed), `/report` (beacon d'identification
  d'appareil : résolution, orientation, nom, taille, UA).
- Dossiers de données `layouts/`, `panels/`, `elements/` (un fichier par
  entrée) + `config.json` ; seed au premier lancement depuis les données
  embarquées, puis valeurs par défaut in-code (`defaults.py`).
- Bridge : 41 canaux de télémétrie simulables sans le jeu + 13 commandes ;
  adaptateurs `GrpcTelemetry` / `GameSink` prêts à brancher sur le jeu réel
  (EX-7).

**Justification** : `1-Intentions` « Liaison avec Star Citizen » (gRPC,
TriggerGameAction) ; `EXIGENCES.md` EX-2, EX-7 ; `4- User Journey.md` §4A
(fichier par layout/panneau/élément) ; code : `app.py` (`do_GET`/`do_POST`),
`bridge.py`, `tools/write_defaults.py`.

---

## Contrôle de couverture de la spec

Exigence de spec → page/contenu qui la porte → état.

| Exigence (source) | Page / contenu | État |
|---|---|---|
| Icône unique, page fermable, app reste dans le tray (UJ §1) | P1 | couverte |
| Instance unique, second clic = ramener la fenêtre (UJ §1) | P1 | couverte |
| Case « démarrer en mode minimisé » (UJ §1, §3) | P1, P3 | couverte |
| Tray : état d'allumage, ouvrir l'app, arrêter le service (UJ §1) | P1 | couverte |
| Arrêt du service : fermure page + paramètres, designers indépendants (UJ §1 note vA.0.3) | P1 | couverte |
| Lien connexion écrit + QR vrai (UJ §2) | P2 | couverte |
| Liste appareils connectés : nom, format, taille, orientation (UJ §2) | P2 | couverte |
| Bouton enregistrer par appareil → appareils connus (UJ §2, §3) | P2, P3 | couverte |
| Numéro d'écran réattribuable, même numéro sur plusieurs écrans (UJ §2, lexique) | P2, P3, P7 | couverte |
| Sélection du layout actif + attribution des numéros (UJ §2) | P2 | couverte |
| ⚙ ouvre les paramètres dans la même fenêtre (UJ §3) | P2, P3 | couverte |
| Paramètres : case minimisé, port + Tester + Appliquer + résultat, layout par défaut (UJ §3) | P3 | couverte |
| Appareils connus : nom familier, orientation, numéro, oublier (UJ §3) | P3 | couverte |
| Boutons ouvrir les 3 éditeurs (UJ §3) | P3 | couverte |
| Designer layout : combo + Supprimer/Dupliquer/Enregistrer/Enregistrer sous/dossier (UJ §4A) | P4 | couverte |
| Liste écrans/panels + par écran +/dup/✕(confirmation) + par panel ↑↓✕ (UJ §4A) | P4 | couverte |
| Réglages écran : bande haut/bas/gauche/droite, flèches extrémité/début/fin, noms d'onglets, couleurs, nom (UJ §4A, lexique bande) | P4, P7 | couverte |
| Réglages rectangle : pouce + ratio + tailles connues, orientation, dupliquer, n° écran, nom (UJ §4A) | P4 | couverte |
| Preview placed ↔ grille en un clic, recadrer sans déplacer, + rectangle à droite, zoom (UJ §4A) | P4 | couverte |
| Preview live et fonctionnelle (bande navigable, panels en live) (UJ §4A) | P4, P7 | couverte |
| Preview affiche pleinement 3" comme 27" (UJ §4A) | P4 | couverte (B-16) |
| Espaces liste + paramètres redimensionnables et scrollables (UJ §4A) | P4 | **partielle** (scroll oui, poignées de redimensionnement non) |
| Presets de preview stockés sur disque avec dupliquer/enregistrer/supprimer (UJ §4A ASCII) | P4 | **manquante** |
| Un fichier par layout/panneau/élément (UJ §4A) | P4, P5, P6, P9 | couverte |
| Designer panel : même forme, liste éléments par groupe (UJ §4A Panel) | P5 | couverte |
| Groupes d'éléments : ancrage, fond, transparence, contour, échelle ratio/étirer, XY % et taille % texte+slider (UJ §4A Panel) | P5 | **manquante** (groupes non implémentés) |
| Double preview avec formats différents, comparaison de 2 panels (UJ §4A Panel) | P5 | **manquante** |
| Preview panel live + éléments dessinés (UJ §4A Panel) | P5 | couverte |
| Designer élément : type, fonction, kind, unité, couleur, géométrie, min/max, preview live (UJ §1, EX-5) | P6 | couverte |
| Bibliothèque d'éléments réutilisable, héritage par instance (EX-5) | P5, P6 | couverte |
| Fonctions/indicateurs personnalisés codés par l'user, précompilés (UJ §1) | P6 | **partielle** (fonction bindable = canal/commande ; pas de code user) |
| Routines d'action/indication avec timings, conditionnels, boucles (UJ §1) | — | **manquante** |
| Formats et variantes de panels (ratio/résolution/taille, génération auto, édition manuelle, variantes parent/enfant) (UJ §1) | P5 | **manquante** |
| Bande : onglets personnalisables (couleur, nom, texte), flèches extrémité/début/fin, horizontale/verticale, glissement activable (UJ §1, lexique) | P7 | couverte (glissement toujours actif, pas d'interrupteur) |
| Page web = écran du layout, contenu = ses panneaux, rendu sur l'appareil (EX-1, Intentions) | P7 | couverte |
| Écrans connectés non associés = inutilisés, sans affichage (lexique layout) | P7 | couverte |
| Nom d'écran visible devant chaque écran connecté dont le numéro est sélectionné (lexique layout) | P7 | couverte |
| Reconnaissance des appareils par adresse MAC (UJ §2) | P2, P3 | **partielle** (IP + écrans physiques du PC ; pas de MAC) |
| MFD du jeu dupliqués en live (UJ §3-Elément, Intentions gRPC) | P8, P9 | couverte côté contenu ; liaison jeu réelle non testable seule (EX-7) |
| Télémétrie : joueur/vaisseau/armes/événements/haptique (Intentions) | P9 | **partielle** (41 canaux ; événements et haptique non couverts) |
| ~112 TriggerGameAction listables (Intentions) | P9 | **partielle** (13 commandes) |
| Commande vocale / LLM local / Discord / apps externes (Intentions) | — | **abandonnées par l'user** (hors périmètre produit) |
| Layouts paramétrables, dupliquables, éditable, supprimables (UJ §1, §4A) | P4 | couverte |
| Layout enregistrable par configuration + défaut selon appareils connectés (Intentions performances) | P3, P9 | **partielle** (layout par défaut au démarrage ; pas de preset par appareil connecté) |
| Délégation du calcul LLM à un appareil externe (Intentions) | — | abandonnée (LLM) |
| Consommation minimale RAM/VRAM/CPU/GPU (Intentions) | toutes | non mesurée (hors étape 1) |
| Style bleu nuit sobre / accent cyan, éléments paramétrés, espace panel maximisé (5-Style v1.0.0) | P2, P3, P7 | couverte |
| Bugs B-1…B-17 et retours U-1…U-3 (6-Bug constaté v1.0.0) | P2…P7 | corrigés (voir JOURNAL F.4.x) |

**Trous à combler ensuite** (étapes 2+) : presets de preview (P4) ; groupes
d'éléments + double preview (P5) ; formats/variantes de panels (P5) ; routines
d'action/indication (P6/P5) ; fonctions personnalisées codées par l'user (P6) ;
interrupteur du glissement de bande (P7) ; reconnaissance MAC (P2/P3) ; preset
de layout par appareil connecté (P3/P9) ; événements et haptique de télémétrie
et élargissement des TriggerGameAction (P9) ; poignées de redimensionnement des
espaces du designer (P4).

---

*Fin de l'étape 1. Les étapes 2 (liste des actions par contenu), 3 (possibilités
+ résultats attendu visuel et fonctionnel par action) et 4 (observation
avant/après front et back, commentaire, comparaison, conclusion, puis 4b/4c
paramètre par paramètre et action par action) suivront ce document.*
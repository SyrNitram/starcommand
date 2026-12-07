# Exigences utilisateur — StarCommand Fork

Note de cadrage. Source : demandes explicites de l'utilisateur (session du 8 déc.).
Statut : **référence avant code** — rien n'est implémenté tant que cette note n'est pas validée/corrigée par l'utilisateur.
Elle complète `JOURNAL.md` (qui raconte l'historique) et les specs du vault `_Docs/01_Projets/003_StarCommand/` (qui racontent l'intention initiale).

---

## 1. Vision en une phrase

Un seul système : des **écrans** (PC, téléphone, autre) définis dans des **éditeurs**, dont le contenu est des **panneaux**, eux-mêmes des grilles d'**éléments** avec des **fonctions** ; l'app fait le pont entre ces écrans et le jeu, et rend tout cela utilisable d'office puis extensible par l'utilisateur.

## 2. Exigences

### EX-1 — Un seul système, pas de surface « deck » à part
La page côté téléphone **est un des écrans du layout sélectionné** ; son contenu **est les panneaux** assignés à cet écran. Tout est le même système.
- Critère d'acceptation : il n'existe aucun chemin de rendu dédié au web ; la page web consomme le même payload écran/panneau que la preview Qt et la page PC.

### EX-2 — L'app met en marche le bridge téléphone/écran → jeu
L'app permet de mettre en marche le bridge entre les écrans (tél, autre écran) et le jeu.
- Critère d'acceptation : un module de bridge explicite, avec (a) actions montantes (écran → jeu) et (b) télémétrie descendante (jeu → écrans) ; un backend simulé permet de tout tester sans le jeu ; le backend réel (gRPC `sc.game.telemetry.v1`) se branche sur la même interface.

### EX-3 — Les éditeurs définissent ce que chaque écran affiche et contrôle
Les éditeurs de layout et de panneau servent à définir ce que chaque écran doit afficher et contrôler.
- Critère d'acceptation : tout champ exposé dans un éditeur a un effet observable sur toutes les surfaces (page PC, preview, page web) sans retouche de code.

### EX-4 — Les panneaux définissent l'usage d'éléments variés
Un panneau définit l'usage d'éléments : boutons, sliders, afficheurs, voyants, texte, autre.
- Critère d'acceptation : chaque type rendu de façon lisible et cohérente sur toutes les surfaces ; un type inconnu se dégrade en texte.

### EX-5 — Les éléments ont des fonctions, redéfinissables par instance
Les éléments peuvent avoir des fonctions définies **dans l'éditeur d'élément** ou **dans l'éditeur de panneau** : même élément, action différente ; même bouton affiché, contrôle différent.
- Critère d'acceptation : l'éditeur de panneau permet de voir et de modifier la fonction **par instance** ; la fonction effective = celle de l'instance, sinon celle de l'élément bibliothèque ; elle est envoyée avec l'action (contrôle) ou bindée au canal (affichage).

### EX-6 — Cohérence avec elle-même : du designer à la page téléphone
L'app doit être cohérente avec elle-même et **tout doit être fonctionnel du designer à la page téléphone**.
- Critère d'acceptation : toute modification dans n'importe quel éditeur se répercute sur la page web et les previews (poll / rechargement), testée par harness, sans modification de code.

### EX-7 — Seule exception : la liaison au jeu, non testable seul
La partie liaison avec le jeu ne peut pas être testée par l'agent seul.
- Critère d'acceptation : l'interface de bridge est prête et documentée ; le backend simulé couvre 100 % du reste ; un branchement réel ne demande qu'un adaptateur.

### EX-8 — Contenu d'office inspiré des MFD du jeu et de sa télémétrie
S'inspirer des MFD du jeu et des contrôles/info accessibles dans la télémétrie du jeu ; prévoir les éléments et les panneaux qui rendent l'app **utilisable d'office**.
- Critère d'acceptation : des layouts/panneaux par défaut couvrent les MFD principaux (navigation, puissance, armement, boucliers, alertes, position, vitalité, configuration…) avec des canaux de télémétrie réalistes et des contrôles qui ont du sens.

### EX-9 — Extensible par l'utilisateur, utilisable depuis son tél ou autre écran
L'utilisateur étend tout cela grâce aux éditeurs et l'utilise grâce à son téléphone ou autre écran.
- Critère d'acceptation : ajouter un layout / écran / panneau / élément / fonction ne demande aucune ligne de code ; enregistrer suffit ; le nouvel usage apparaît immédiatement sur les surfaces.

## 3. Conséquences techniques que ces exigences impliquent

1. **`fonction` est l'unité d'action et d'affichage** : un afficheur/voyant/jauge se binde sur un canal de télémétrie (sa fonction) ; un bouton/slider envoie sa fonction avec sa valeur.
2. **La page web n'est pas un rendu à part** : c'est un écran du layout rendu comme les autres (EX-1). La « vue layout 2D » du web est un confort, pas un système parallèle.
3. **Un seul rendu de panneau** partagé (widget Qt + réplique web fidèle au même style), donc toute évolution de rendu se fait une fois et se propage.
4. **Télémétrie** : carte canal → valeur, servie aux surfaces ; mock déterministe maintenant, source réelle derrière la même interface.
5. **Actions** : payload `{layout, écran, panneau, élément, fonction, valeur}` → bridge → sink (simulé : journal + notification tray ; réel : adaptateur jeu).
6. **Ordre de priorité implicite** : d'abord la cohérence designer → surfaces (EX-3/5/6), puis le contenu d'office (EX-8), puis le bridge réel (EX-2/7).

## 4. État constaté au 8 déc. (audit, avant de coder)

- Le champ `fonction` **existe déjà** dans le modèle : éléments (`elements/*.json`), instances dans les panneaux (`panels/*.json`, ex. `vehicle.annunciators.pwr`), combo éditable dans l'éditeur d'élément, affichage `→ fonction` dans les preview panneau/élément.
- **Mais il n'est branché sur rien** : la page web l'ignore, la preview Qt l'ignore, `/api/action` n'emporte pas la fonction, la télémétrie mock n'est pas bindée sur des canaux.
- L'éditeur de panneau **affiche** la fonction par instance mais ne la laisse **pas modifier**.
- Les panneaux par défaut ont des noms et canaux flavor Star Citizen (MFD Navigation / Puissance / Armement / Boucliers / Alertes / Position / Vitalité, `vehicle.annunciators.*`) : base à compléter, pas à recommencer.
- La page web a désormais un rendu fidèle au style Qt et une « vue layout » 2D (lot F.2.4), mais reste un consommateur passif des données.

## 5. Questions ouvertes à trancher avec l'utilisateur

1. Liste des canaux de télémétrie à couvrir d'office (au-delà de `vehicle.annunciators.*` : physique, puissance, armement…) ?
2. Ordre de priorité des MFD par défaut ?
3. Voix / Discord / Obsidian : dans le périmètre maintenant ou plus tard ?
4. La « vue layout » web et les captures de démo : on les garde comme comforts ou on les retire pour ne laisser qu'EX-1 strict ?
## 6. Statut d'implémentation (8 déc., lot F.3.0/F.3.1)

- EX-1 : OK — la page web est un écran du layout rendu par le même système ; la vue
  « desk » web et la démo ont été retirées (strict EX-1).
- EX-2 : OK — `bridge.py` (TelemetrySource/ActionSink/Bridge) ; backend simulé
  (SimTelemetry) + adaptateurs stubs (GrpcTelemetry, GameSink).
- EX-3 : OK — chaque champ d'éditeur a un effet sur toutes les surfaces (payload
  deck + previews + web), testé par harness.
- EX-4 : OK — types bouton/slider/afficheur/voyant/texte rendus sur toutes les
  surfaces ; type inconnu dégradé en texte.
- EX-5 : OK — fonction éditable par instance dans le designer de panneau ;
  héritage bibliothèque par `"from"` avec écrasement par l'instance.
- EX-6 : OK — poll `/api/deck` 8 s + re-render ; harness vérifie payload, bindings,
  actions montantes.
- EX-7 : OK — interface prête + stubs documentés ; 100 % du reste testable seul.
- EX-8 : OK — 10 panneaux MFD SC, 13 éléments, 4 layouts (defaults.py, dumpés en
  JSON par tools/write_defaults.py).
- EX-9 : OK — ajout layout/écran/panneau/élément/fonction sans code ; save →
  surfaces immediately.

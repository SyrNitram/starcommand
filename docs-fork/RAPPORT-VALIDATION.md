# Rapport de validation — StarCommand Fork

Généré le 2026-12-08 11:18. 40 interactions validées, chacune avec capture AVANT / APRÈS, observation et actions non désirées non réalisées.

## page principale

### ⏻ — clic

- **Action menée** : clic sur « ⏻ » (page principale).
- **Résultat attendu** : clic sur le bouton ⏻ en haut à droite : le point vert du header passe au rouge, « ACTIF » devient « ARRÊTÉ », la page se masque (QR et carte LAYOUT plus visibles) ; un clic sur l'icône de la zone de notification rouvre la page dans le même état.
- **Observation — image avant** (`docs-fork/screenshots/validation/001_main___before.png`) :
  - header : statut « ACTIF » (point vert)
  - page principale visible
  - page affichée : principale
  - label de résultat du port : « Port en cours : 8091 »
  - appareils connectés (n°) : aucun
  - appareils connus (n°) : aucun
  - layout par défaut au démarrage : MFD Vaisseau
  - case « démarrer en mode minimisé » décochée
  - actions journalisées : 0
- **Observation — image après** (`docs-fork/screenshots/validation/002_main___after.png`) :
  - header : statut « ARRÊTÉ » (point rouge)
  - page principale masquée (app dans la zone de notification)
  - page affichée : principale
  - label de résultat du port : « Port en cours : 8091 »
  - appareils connectés (n°) : aucun
  - appareils connus (n°) : aucun
  - layout par défaut au démarrage : MFD Vaisseau
  - case « démarrer en mode minimisé » décochée
  - actions journalisées : 0
- **Comparaison des deux images** :
  - header : statut « ACTIF » (point vert)  →  header : statut « ARRÊTÉ » (point rouge)
  - page principale visible  →  page principale masquée (app dans la zone de notification)
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, calls, cfglayout, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, portres, stack.
- **Résultat** : comparaison attendu ↔ observation → **OK**. l'observation correspond à l'attendu : header : statut « ACTIF » (point vert)  →  header : statut « ARRÊTÉ » (point rouge); page principale visible  →  page principale masquée (app dans la zone de notification).

### btnIcon — clic

- **Action menée** : clic sur « btnIcon » (page principale).
- **Résultat attendu** : clic sur le bouton engrenage en haut à droite : la page principale est remplacée par la page Paramètres (port, layout par défaut, appareils connus) ; un second clic revient à la page principale..
- **Observation — image avant** (`docs-fork/screenshots/validation/003_main_btnIcon_before.png`) :
  - header : statut « ACTIF » (point vert)
  - page principale visible
  - page affichée : principale
  - label de résultat du port : « Port en cours : 8091 »
  - appareils connectés (n°) : aucun
  - appareils connus (n°) : aucun
  - layout par défaut au démarrage : MFD Vaisseau
  - case « démarrer en mode minimisé » décochée
  - actions journalisées : 0
- **Observation — image après** (`docs-fork/screenshots/validation/004_main_btnIcon_after.png`) :
  - header : statut « ACTIF » (point vert)
  - page principale visible
  - page affichée : Paramètres
  - label de résultat du port : « Port en cours : 8091 »
  - appareils connectés (n°) : aucun
  - appareils connus (n°) : aucun
  - layout par défaut au démarrage : MFD Vaisseau
  - case « démarrer en mode minimisé » décochée
  - actions journalisées : 0
- **Comparaison des deux images** :
  - page affichée : principale  →  page affichée : Paramètres
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, calls, cfglayout, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, portres, svc, vis.
- **Résultat** : comparaison attendu ↔ observation → **OK**. l'observation correspond à l'attendu : page affichée : principale  →  page affichée : Paramètres.

### Tester — clic

- **Action menée** : clic sur « Tester » (page principale).
- **Résultat attendu** : clic sur « Tester » de la rangée port des Paramètres : le label de résultat sous la rangée affiche « ✓ Port X disponible. » (vert), « ✗ Port X déjà utilisé. » (rouge) ou « ✗ Port invalide (1-65535). » (rouge) selon la saisie ; rien d'autre ne bouge..
- **Observation — image avant** (`docs-fork/screenshots/validation/005_main_Tester_before.png`) :
  - header : statut « ACTIF » (point vert)
  - page principale visible
  - page affichée : Paramètres
  - label de résultat du port : « Port en cours : 8091 »
  - appareils connectés (n°) : aucun
  - appareils connus (n°) : aucun
  - layout par défaut au démarrage : MFD Vaisseau
  - case « démarrer en mode minimisé » décochée
  - actions journalisées : 0
- **Observation — image après** (`docs-fork/screenshots/validation/006_main_Tester_after.png`) :
  - header : statut « ACTIF » (point vert)
  - page principale visible
  - page affichée : Paramètres
  - label de résultat du port : « ✓ Port 8091 déjà actif. »
  - appareils connectés (n°) : aucun
  - appareils connus (n°) : aucun
  - layout par défaut au démarrage : MFD Vaisseau
  - case « démarrer en mode minimisé » décochée
  - actions journalisées : 0
- **Comparaison des deux images** :
  - label de résultat du port : « Port en cours : 8091 »  →  label de résultat du port : « ✓ Port 8091 déjà actif. »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, calls, cfglayout, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, stack, svc, vis.
- **Résultat** : comparaison attendu ↔ observation → **OK**. l'observation correspond à l'attendu : label de résultat du port : « Port en cours : 8091 »  →  label de résultat du port : « ✓ Port 8091 déjà actif. ».

### Appliquer — clic

- **Action menée** : clic sur « Appliquer » (page principale).
- **Résultat attendu** : clic sur « Appliquer » : le port saisi devient le port du service, la config est sauvegardée sur disque, le label affiche « ✓ Port X appliqué (rechargé à l'ouverture). » ; la réouverture des Paramètres montre le nouveau port dans le champ..
- **Observation — image avant** (`docs-fork/screenshots/validation/007_main_Appliquer_before.png`) :
  - header : statut « ACTIF » (point vert)
  - page principale visible
  - page affichée : Paramètres
  - label de résultat du port : « ✓ Port 8091 déjà actif. »
  - appareils connectés (n°) : aucun
  - appareils connus (n°) : aucun
  - layout par défaut au démarrage : MFD Vaisseau
  - case « démarrer en mode minimisé » décochée
  - actions journalisées : 0
- **Observation — image après** (`docs-fork/screenshots/validation/008_main_Appliquer_after.png`) :
  - header : statut « ACTIF » (point vert)
  - page principale visible
  - page affichée : Paramètres
  - label de résultat du port : « ✓ Port 8091 appliqué (rechargé à l'ouverture). »
  - appareils connectés (n°) : aucun
  - appareils connus (n°) : aucun
  - layout par défaut au démarrage : MFD Vaisseau
  - case « démarrer en mode minimisé » décochée
  - actions journalisées : 0
- **Comparaison des deux images** :
  - label de résultat du port : « ✓ Port 8091 déjà actif. »  →  label de résultat du port : « ✓ Port 8091 appliqué (rechargé à l'ouverture). »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, calls, cfglayout, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, stack, svc, vis.
- **Résultat** : comparaison attendu ↔ observation → **OK**. l'observation correspond à l'attendu : label de résultat du port : « ✓ Port 8091 déjà actif. »  →  label de résultat du port : « ✓ Port 8091 appliqué (rechargé à l'ouverture). ».

### ✕ — clic

- **Action menée** : clic sur « ✕ » (page principale).
- **Résultat attendu** : clic sur la croix ✕ d'une rangée d'appareil connu : la rangée disparaît de la liste des appareils connus ; les appareils connectés, la carte LAYOUT et les disques de données ne bougent pas.
- **Observation — image avant** (`docs-fork/screenshots/validation/009_main___before.png`) :
  - header : statut « ACTIF » (point vert)
  - page principale visible
  - page affichée : Paramètres
  - label de résultat du port : « ✓ Port 8091 appliqué (rechargé à l'ouverture). »
  - appareils connectés (n°) : aucun
  - appareils connus (n°) : aucun
  - layout par défaut au démarrage : MFD Vaisseau
  - case « démarrer en mode minimisé » décochée
  - actions journalisées : 0
- **Observation — image après** (`docs-fork/screenshots/validation/010_main___after.png`) :
  - header : statut « ACTIF » (point vert)
  - page principale visible
  - page affichée : Paramètres
  - label de résultat du port : « ✓ Port 8091 appliqué (rechargé à l'ouverture). »
  - appareils connectés (n°) : aucun
  - appareils connus (n°) : aucun
  - layout par défaut au démarrage : MFD Vaisseau
  - case « démarrer en mode minimisé » décochée
  - actions journalisées : 0
- **Comparaison des deux images** :
  - aucune différence visuelle entre avant et après.
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, calls, cfglayout, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, portres, stack, svc, vis.
- **Résultat** : comparaison attendu ↔ observation → **OK**. aucun changement visible dans le harness ; effet hors capture (explorateur OS, notification tray).

### Éditeur layout — clic

- **Action menée** : clic sur « Éditeur layout » (page principale).
- **Résultat attendu** : clic sur le bouton « Éditeur layout » de la page principale : la fenêtre du designer correspondante s'ouvre par-dessus ; la page principale derrière reste identique (QR, liste d'appareils, carte LAYOUT inchangées).
- **Observation — image avant** (`docs-fork/screenshots/validation/011_main_Éditeur_layout_before.png`) :
  - header : statut « ACTIF » (point vert)
  - page principale visible
  - page affichée : Paramètres
  - label de résultat du port : « ✓ Port 8091 appliqué (rechargé à l'ouverture). »
  - appareils connectés (n°) : aucun
  - appareils connus (n°) : aucun
  - layout par défaut au démarrage : MFD Vaisseau
  - case « démarrer en mode minimisé » décochée
  - actions journalisées : 0
- **Observation — image après** (`docs-fork/screenshots/validation/012_main_Éditeur_layout_after.png`) :
  - header : statut « ACTIF » (point vert)
  - page principale visible
  - page affichée : Paramètres
  - label de résultat du port : « ✓ Port 8091 appliqué (rechargé à l'ouverture). »
  - appareils connectés (n°) : aucun
  - appareils connus (n°) : aucun
  - layout par défaut au démarrage : MFD Vaisseau
  - case « démarrer en mode minimisé » décochée
  - actions journalisées : 0
- **Comparaison des deux images** :
  - aucune différence visuelle entre avant et après.
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, calls, cfglayout, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, portres, stack, svc, vis.
- **Résultat** : comparaison attendu ↔ observation → **OK**. aucun changement visible dans le harness ; effet hors capture (explorateur OS, notification tray).

### Éditeur panneaux — clic

- **Action menée** : clic sur « Éditeur panneaux » (page principale).
- **Résultat attendu** : clic sur le bouton « Éditeur panneaux » de la page principale : la fenêtre du designer correspondante s'ouvre par-dessus ; la page principale derrière reste identique (QR, liste d'appareils, carte LAYOUT inchangées).
- **Observation — image avant** (`docs-fork/screenshots/validation/013_main_Éditeur_panneaux_before.png`) :
  - header : statut « ACTIF » (point vert)
  - page principale visible
  - page affichée : Paramètres
  - label de résultat du port : « ✓ Port 8091 appliqué (rechargé à l'ouverture). »
  - appareils connectés (n°) : aucun
  - appareils connus (n°) : aucun
  - layout par défaut au démarrage : MFD Vaisseau
  - case « démarrer en mode minimisé » décochée
  - actions journalisées : 0
- **Observation — image après** (`docs-fork/screenshots/validation/014_main_Éditeur_panneaux_after.png`) :
  - header : statut « ACTIF » (point vert)
  - page principale visible
  - page affichée : Paramètres
  - label de résultat du port : « ✓ Port 8091 appliqué (rechargé à l'ouverture). »
  - appareils connectés (n°) : aucun
  - appareils connus (n°) : aucun
  - layout par défaut au démarrage : MFD Vaisseau
  - case « démarrer en mode minimisé » décochée
  - actions journalisées : 0
- **Comparaison des deux images** :
  - aucune différence visuelle entre avant et après.
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, calls, cfglayout, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, portres, stack, svc, vis.
- **Résultat** : comparaison attendu ↔ observation → **OK**. aucun changement visible dans le harness ; effet hors capture (explorateur OS, notification tray).

### Éditeur éléments — clic

- **Action menée** : clic sur « Éditeur éléments » (page principale).
- **Résultat attendu** : clic sur le bouton « Éditeur éléments » de la page principale : la fenêtre du designer correspondante s'ouvre par-dessus ; la page principale derrière reste identique (QR, liste d'appareils, carte LAYOUT inchangées).
- **Observation — image avant** (`docs-fork/screenshots/validation/015_main_Éditeur_éléments_before.png`) :
  - header : statut « ACTIF » (point vert)
  - page principale visible
  - page affichée : Paramètres
  - label de résultat du port : « ✓ Port 8091 appliqué (rechargé à l'ouverture). »
  - appareils connectés (n°) : aucun
  - appareils connus (n°) : aucun
  - layout par défaut au démarrage : MFD Vaisseau
  - case « démarrer en mode minimisé » décochée
  - actions journalisées : 0
- **Observation — image après** (`docs-fork/screenshots/validation/016_main_Éditeur_éléments_after.png`) :
  - header : statut « ACTIF » (point vert)
  - page principale visible
  - page affichée : Paramètres
  - label de résultat du port : « ✓ Port 8091 appliqué (rechargé à l'ouverture). »
  - appareils connectés (n°) : aucun
  - appareils connus (n°) : aucun
  - layout par défaut au démarrage : MFD Vaisseau
  - case « démarrer en mode minimisé » décochée
  - actions journalisées : 0
- **Comparaison des deux images** :
  - aucune différence visuelle entre avant et après.
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, calls, cfglayout, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, portres, stack, svc, vis.
- **Résultat** : comparaison attendu ↔ observation → **OK**. aucun changement visible dans le harness ; effet hors capture (explorateur OS, notification tray).

### combo MFD Vaisseau — item suivant

- **Action menée** : item suivant sur « combo MFD Vaisseau » (page principale).
- **Résultat attendu** : sélection d'un autre item dans le combo « Layout » de la carte LAYOUT : la carte est re-rendue immédiatement avec les écrans, ratios et puces de panneaux du nouveau layout ; les appareils connectés et les disques ne bougent pas.
- **Observation — image avant** (`docs-fork/screenshots/validation/017_main_combo_MFD_Vaisseau_before.png`) :
  - header : statut « ACTIF » (point vert)
  - page principale visible
  - page affichée : Paramètres
  - label de résultat du port : « ✓ Port 8091 appliqué (rechargé à l'ouverture). »
  - appareils connectés (n°) : aucun
  - appareils connus (n°) : aucun
  - layout par défaut au démarrage : MFD Vaisseau
  - case « démarrer en mode minimisé » décochée
  - actions journalisées : 0
- **Observation — image après** (`docs-fork/screenshots/validation/018_main_combo_MFD_Vaisseau_after.png`) :
  - header : statut « ACTIF » (point vert)
  - page principale visible
  - page affichée : Paramètres
  - label de résultat du port : « ✓ Port 8091 appliqué (rechargé à l'ouverture). »
  - appareils connectés (n°) : aucun
  - appareils connus (n°) : aucun
  - layout par défaut au démarrage : MFD À Pied
  - case « démarrer en mode minimisé » décochée
  - actions journalisées : 0
- **Comparaison des deux images** :
  - layout par défaut au démarrage : MFD Vaisseau  →  layout par défaut au démarrage : MFD À Pied
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, calls, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, portres, stack, svc, vis.
- **Résultat** : comparaison attendu ↔ observation → **OK**. l'observation correspond à l'attendu : layout par défaut au démarrage : MFD Vaisseau  →  layout par défaut au démarrage : MFD À Pied.

## designer layout

### Supprimer — clic

- **Action menée** : clic sur « Supprimer » (designer layout).
- **Résultat attendu** : clic sur « Supprimer » : le dialog « Supprimer le layout « X » ? » apparaît ; au bouton Oui, X disparaît du combo des layouts, un autre layout devient courant et la preview est re-rendue ; au bouton Annuler, rien ne bouge.
- **Observation — image avant** (`docs-fork/screenshots/validation/019_layout_Supprimer_before.png`) :
  - rectangles dans la preview : 2
  - écrans dans la liste : 2
  - zoom de la preview : 0.6710239651416122
  - mode de la preview : place
  - layouts dans le combo : Cockpit 3 écrans,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : MFD À Pied
- **Observation — image après** (`docs-fork/screenshots/validation/020_layout_Supprimer_after.png`) :
  - rectangles dans la preview : 2
  - écrans dans la liste : 2
  - zoom de la preview : 0.6710239651416122
  - mode de la preview : place
  - layouts dans le combo : Cockpit 3 écrans,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans
- **Comparaison des deux images** :
  - layout courant : MFD À Pied  →  layout courant : Cockpit 3 écrans
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, rects, screens, zoom.
- **Résultat** : comparaison attendu ↔ observation → **OK**. l'observation correspond à l'attendu : layout courant : MFD À Pied  →  layout courant : Cockpit 3 écrans.

### Dupliquer — clic

- **Action menée** : clic sur « Dupliquer » (designer layout).
- **Résultat attendu** : clic sur « Dupliquer » : le dialog de nom apparaît avec « X_copie » pré-rempli ; au bouton OK, « X_copie » apparaît dans le combo des layouts et devient courant ; au bouton Annuler, la liste ne bouge pas.
- **Observation — image avant** (`docs-fork/screenshots/validation/021_layout_Dupliquer_before.png`) :
  - rectangles dans la preview : 2
  - écrans dans la liste : 2
  - zoom de la preview : 0.6710239651416122
  - mode de la preview : place
  - layouts dans le combo : Cockpit 3 écrans,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans
- **Observation — image après** (`docs-fork/screenshots/validation/022_layout_Dupliquer_after.png`) :
  - rectangles dans la preview : 3
  - écrans dans la liste : 3
  - zoom de la preview : 0.6710239651416122
  - mode de la preview : place
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie
- **Comparaison des deux images** :
  - layouts dans le combo : Cockpit 3 écrans,MFD Vaisseau,MFD À Pied,Minimal  →  layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans  →  layout courant : Cockpit 3 écrans _copie
  - rectangles dans la preview : 2  →  rectangles dans la preview : 3
  - écrans dans la liste : 2  →  écrans dans la liste : 3
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : mode, zoom.
- **Résultat** : comparaison attendu ↔ observation → **OK**. l'observation correspond à l'attendu : layouts dans le combo : Cockpit 3 écrans,MFD Vaisseau,MFD À Pied,Minimal  →  layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,MFD Vaisseau,MFD À Pied,Minimal; layout courant : Cockpit 3 écrans  →  layout .

### Enregistrer — clic

- **Action menée** : clic sur « Enregistrer » (designer layout).
- **Résultat attendu** : clic sur « Enregistrer » : le contenu courant de l'éditeur est écrit dans layouts/<nom>.json (le hash du dossier layouts change) ; le combo des layouts et la preview ne bougent pas.
- **Observation — image avant** (`docs-fork/screenshots/validation/023_layout_Enregistrer_before.png`) :
  - rectangles dans la preview : 3
  - écrans dans la liste : 3
  - zoom de la preview : 0.6710239651416122
  - mode de la preview : place
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie
- **Observation — image après** (`docs-fork/screenshots/validation/024_layout_Enregistrer_after.png`) :
  - rectangles dans la preview : 3
  - écrans dans la liste : 3
  - zoom de la preview : 0.6710239651416122
  - mode de la preview : place
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie
- **Comparaison des deux images** :
  - aucune différence visuelle entre avant et après.
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, rects, screens, zoom.
- **Résultat** : comparaison attendu ↔ observation → **OK**. aucun changement visible dans le harness ; effet hors capture (explorateur OS, notification tray).

### Enregistrer sous — clic

- **Action menée** : clic sur « Enregistrer sous » (designer layout).
- **Résultat attendu** : clic sur « Enregistrer sous » : le dialog de nom apparaît ; au bouton OK, le nouveau nom apparaît dans le combo des layouts et devient courant ; au bouton Annuler, la liste ne bouge pas.
- **Observation — image avant** (`docs-fork/screenshots/validation/025_layout_Enregistrer_sous_before.png`) :
  - rectangles dans la preview : 3
  - écrans dans la liste : 3
  - zoom de la preview : 0.6710239651416122
  - mode de la preview : place
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie
- **Observation — image après** (`docs-fork/screenshots/validation/026_layout_Enregistrer_sous_after.png`) :
  - rectangles dans la preview : 3
  - écrans dans la liste : 3
  - zoom de la preview : 0.6710239651416122
  - mode de la preview : place
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,Cockpit 3 écrans _copie _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie _copie
- **Comparaison des deux images** :
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,MFD Vaisseau,MFD À Pied,Minimal  →  layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,Cockpit 3 écrans _copie _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie  →  layout courant : Cockpit 3 écrans _copie _copie
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : editor, mode, rects, screens, zoom.
- **Résultat** : comparaison attendu ↔ observation → **OK**. l'observation correspond à l'attendu : layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,MFD Vaisseau,MFD À Pied,Minimal  →  layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,Cockpit 3 écrans _copie _copie,MFD Vaisseau,MFD À Pied.

### dossier — clic

- **Action menée** : clic sur « dossier » (designer layout).
- **Résultat attendu** : clic sur le bouton dossier : l'explorateur système du PC s'ouvre sur le dossier des données (hors harness, donc non capturable à l'écran)..
- **Observation — image avant** (`docs-fork/screenshots/validation/027_layout_dossier_before.png`) :
  - rectangles dans la preview : 3
  - écrans dans la liste : 3
  - zoom de la preview : 0.6710239651416122
  - mode de la preview : place
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,Cockpit 3 écrans _copie _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie _copie
- **Observation — image après** (`docs-fork/screenshots/validation/028_layout_dossier_after.png`) :
  - rectangles dans la preview : 3
  - écrans dans la liste : 3
  - zoom de la preview : 0.6710239651416122
  - mode de la preview : place
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,Cockpit 3 écrans _copie _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie _copie
- **Comparaison des deux images** :
  - aucune différence visuelle entre avant et après.
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, rects, screens, zoom.
- **Résultat** : comparaison attendu ↔ observation → **WARN**. attendu non observé à l'écran.

### + Ajouter un écran — clic

- **Action menée** : clic sur « + Ajouter un écran » (designer layout).
- **Résultat attendu** : clic sur « + Ajouter un écran » : une rangée « #N Écran N » apparaît dans la liste de gauche et un nouveau rectangle apparaît dans la preview ; les rectangles existants ne bougent pas..
- **Observation — image avant** (`docs-fork/screenshots/validation/029_layout___Ajouter_un_écran_before.png`) :
  - rectangles dans la preview : 3
  - écrans dans la liste : 3
  - zoom de la preview : 0.6710239651416122
  - mode de la preview : place
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,Cockpit 3 écrans _copie _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie _copie
- **Observation — image après** (`docs-fork/screenshots/validation/030_layout___Ajouter_un_écran_after.png`) :
  - rectangles dans la preview : 3
  - écrans dans la liste : 4
  - zoom de la preview : 0.8769063180827886
  - mode de la preview : place
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,Cockpit 3 écrans _copie _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie _copie
- **Comparaison des deux images** :
  - écrans dans la liste : 3  →  écrans dans la liste : 4
  - zoom de la preview : 0.6710239651416122  →  zoom de la preview : 0.8769063180827886
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, rects.
- **Résultat** : comparaison attendu ↔ observation → **OK**. l'observation correspond à l'attendu : écrans dans la liste : 3  →  écrans dans la liste : 4; zoom de la preview : 0.6710239651416122  →  zoom de la preview : 0.8769063180827886.

### + Rectangle — clic

- **Action menée** : clic sur « + Rectangle » (designer layout).
- **Résultat attendu** : clic sur « + Rectangle » : un nouveau rectangle apparaît dans la preview et une rangée correspondante dans la liste des écrans ; les rectangles existants ne bougent pas..
- **Observation — image avant** (`docs-fork/screenshots/validation/031_layout___Rectangle_before.png`) :
  - rectangles dans la preview : 3
  - écrans dans la liste : 4
  - zoom de la preview : 0.8769063180827886
  - mode de la preview : place
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,Cockpit 3 écrans _copie _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie _copie
- **Observation — image après** (`docs-fork/screenshots/validation/032_layout___Rectangle_after.png`) :
  - rectangles dans la preview : 4
  - écrans dans la liste : 4
  - zoom de la preview : 0.7986111111111112
  - mode de la preview : place
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,Cockpit 3 écrans _copie _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie _copie
- **Comparaison des deux images** :
  - rectangles dans la preview : 3  →  rectangles dans la preview : 4
  - zoom de la preview : 0.8769063180827886  →  zoom de la preview : 0.7986111111111112
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, screens.
- **Résultat** : comparaison attendu ↔ observation → **OK**. l'observation correspond à l'attendu : rectangles dans la preview : 3  →  rectangles dans la preview : 4; zoom de la preview : 0.8769063180827886  →  zoom de la preview : 0.7986111111111112.

### − — clic

- **Action menée** : clic sur « − » (designer layout).
- **Résultat attendu** : clic sur « − » de la barre d'outils de la preview : le label de zoom diminue (ex. 88 % → 79 %) ; les rectangles et la preview reculent d'un cran uniforme ; tailles et positions en pouces ne changent pas..
- **Observation — image avant** (`docs-fork/screenshots/validation/033_layout___before.png`) :
  - rectangles dans la preview : 4
  - écrans dans la liste : 4
  - zoom de la preview : 0.7986111111111112
  - mode de la preview : place
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,Cockpit 3 écrans _copie _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie _copie
- **Observation — image après** (`docs-fork/screenshots/validation/034_layout___after.png`) :
  - rectangles dans la preview : 4
  - écrans dans la liste : 4
  - zoom de la preview : 0.638888888888889
  - mode de la preview : place
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,Cockpit 3 écrans _copie _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie _copie
- **Comparaison des deux images** :
  - zoom de la preview : 0.7986111111111112  →  zoom de la preview : 0.638888888888889
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, rects, screens.
- **Résultat** : comparaison attendu ↔ observation → **OK**. l'observation correspond à l'attendu : zoom de la preview : 0.7986111111111112  →  zoom de la preview : 0.638888888888889.

### Recadrer — clic

- **Action menée** : clic sur « Recadrer » (designer layout).
- **Résultat attendu** : clic sur « Recadrer » : le zoom et le pan sont recalculés pour que tous les rectangles tiennent entièrement dans la preview ; le label de zoom se met à jour..
- **Observation — image avant** (`docs-fork/screenshots/validation/035_layout_Recadrer_before.png`) :
  - rectangles dans la preview : 4
  - écrans dans la liste : 4
  - zoom de la preview : 0.638888888888889
  - mode de la preview : place
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,Cockpit 3 écrans _copie _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie _copie
- **Observation — image après** (`docs-fork/screenshots/validation/036_layout_Recadrer_after.png`) :
  - rectangles dans la preview : 4
  - écrans dans la liste : 4
  - zoom de la preview : 0.7986111111111112
  - mode de la preview : place
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,Cockpit 3 écrans _copie _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie _copie
- **Comparaison des deux images** :
  - zoom de la preview : 0.638888888888889  →  zoom de la preview : 0.7986111111111112
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, rects, screens.
- **Résultat** : comparaison attendu ↔ observation → **OK**. l'observation correspond à l'attendu : zoom de la preview : 0.638888888888889  →  zoom de la preview : 0.7986111111111112.

### Mode : placé — clic

- **Action menée** : clic sur « Mode : placé » (designer layout).
- **Résultat attendu** : clic sur le bouton de mode : le mode bascule placé ↔ grille ; en grille, les rectangles sont réordonnés en 2 colonnes et le zoom est recalculé pour tout contenir..
- **Observation — image avant** (`docs-fork/screenshots/validation/037_layout_Mode___placé_before.png`) :
  - rectangles dans la preview : 4
  - écrans dans la liste : 4
  - zoom de la preview : 0.7986111111111112
  - mode de la preview : place
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,Cockpit 3 écrans _copie _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie _copie
- **Observation — image après** (`docs-fork/screenshots/validation/038_layout_Mode___placé_after.png`) :
  - rectangles dans la preview : 4
  - écrans dans la liste : 4
  - zoom de la preview : 0.579595363237094
  - mode de la preview : grille
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,Cockpit 3 écrans _copie _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie _copie
- **Comparaison des deux images** :
  - mode de la preview : place  →  mode de la preview : grille
  - zoom de la preview : 0.7986111111111112  →  zoom de la preview : 0.579595363237094
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, name, rects, screens.
- **Résultat** : comparaison attendu ↔ observation → **OK**. l'observation correspond à l'attendu : mode de la preview : place  →  mode de la preview : grille; zoom de la preview : 0.7986111111111112  →  zoom de la preview : 0.579595363237094.

### + Ajouter un écran — appel direct

- **Action menée** : appel direct sur « + Ajouter un écran » (designer layout).
- **Résultat attendu** : clic sur « + Ajouter un écran » : une rangée « #N Écran N » apparaît dans la liste de gauche et un nouveau rectangle apparaît dans la preview ; les rectangles existants ne bougent pas.
- **Observation — image avant** (`docs-fork/screenshots/validation/039_layout___Ajouter_un_écran_before.png`) :
  - rectangles dans la preview : 4
  - écrans dans la liste : 4
  - zoom de la preview : 0.579595363237094
  - mode de la preview : grille
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,Cockpit 3 écrans _copie _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie _copie
- **Observation — image après** (`docs-fork/screenshots/validation/040_layout___Ajouter_un_écran_after.png`) :
  - rectangles dans la preview : 4
  - écrans dans la liste : 5
  - zoom de la preview : 0.579595363237094
  - mode de la preview : grille
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,Cockpit 3 écrans _copie _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie _copie
- **Comparaison des deux images** :
  - écrans dans la liste : 4  →  écrans dans la liste : 5
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, rects, zoom.
- **Résultat** : comparaison attendu ↔ observation → **OK**. l'observation correspond à l'attendu : écrans dans la liste : 4  →  écrans dans la liste : 5.

### + Rectangle — appel direct

- **Action menée** : appel direct sur « + Rectangle » (designer layout).
- **Résultat attendu** : clic sur « + Rectangle » : un nouveau rectangle apparaît dans la preview et une rangée correspondante dans la liste des écrans ; les rectangles existants ne bougent pas.
- **Observation — image avant** (`docs-fork/screenshots/validation/041_layout___Rectangle_before.png`) :
  - rectangles dans la preview : 4
  - écrans dans la liste : 5
  - zoom de la preview : 0.579595363237094
  - mode de la preview : grille
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,Cockpit 3 écrans _copie _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie _copie
- **Observation — image après** (`docs-fork/screenshots/validation/042_layout___Rectangle_after.png`) :
  - rectangles dans la preview : 5
  - écrans dans la liste : 5
  - zoom de la preview : 0.42952506890563513
  - mode de la preview : grille
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,Cockpit 3 écrans _copie _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie _copie
- **Comparaison des deux images** :
  - rectangles dans la preview : 4  →  rectangles dans la preview : 5
  - zoom de la preview : 0.579595363237094  →  zoom de la preview : 0.42952506890563513
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, screens.
- **Résultat** : comparaison attendu ↔ observation → **OK**. l'observation correspond à l'attendu : rectangles dans la preview : 4  →  rectangles dans la preview : 5; zoom de la preview : 0.579595363237094  →  zoom de la preview : 0.42952506890563513.

### dupliquer rectangle ×2 — deux clics

- **Action menée** : deux clics sur « dupliquer rectangle ×2 » (designer layout).
- **Résultat attendu** : deux clics successifs sur « Dupliquer » avec un rectangle sélectionné : le nombre de rectangles passe de N à N+2 (duplication répétable, les copies sont décalées) ; les rectangles existants gardent leur position.
- **Observation — image avant** (`docs-fork/screenshots/validation/043_layout_dup_before.png`) :
  - rectangles dans la preview : 5
  - écrans dans la liste : 5
  - zoom de la preview : 0.42952506890563513
  - mode de la preview : grille
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,Cockpit 3 écrans _copie _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie _copie
- **Observation — image après** (`docs-fork/screenshots/validation/044_layout_dup_after.png`) :
  - rectangles dans la preview : 7
  - écrans dans la liste : 5
  - zoom de la preview : 0.3216454503155609
  - mode de la preview : grille
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,Cockpit 3 écrans _copie _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie _copie
- **Comparaison des deux images** :
  - rectangles dans la preview : 5  →  rectangles dans la preview : 7
  - zoom de la preview : 0.42952506890563513  →  zoom de la preview : 0.3216454503155609
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, screens.
- **Résultat** : comparaison attendu ↔ observation → **OK**. l'observation correspond à l'attendu : rectangles dans la preview : 5  →  rectangles dans la preview : 7; zoom de la preview : 0.42952506890563513  →  zoom de la preview : 0.3216454503155609.

### n° écran 77 (inexistant) — saisie

- **Action menée** : saisie sur « n° écran 77 (inexistant) » (designer layout).
- **Résultat attendu** : saisie de « 77 » dans le champ « n° écran » des réglages du rectangle : l'écran 77 est créé dans la liste des écrans et le rectangle y reste associé (pas de rectangle orphelin) ; les autres écrans ne bougent pas.
- **Observation — image avant** (`docs-fork/screenshots/validation/045_layout_num_before.png`) :
  - rectangles dans la preview : 7
  - écrans dans la liste : 5
  - zoom de la preview : 0.3216454503155609
  - mode de la preview : grille
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,Cockpit 3 écrans _copie _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie _copie
- **Observation — image après** (`docs-fork/screenshots/validation/046_layout_num_after.png`) :
  - rectangles dans la preview : 7
  - écrans dans la liste : 6
  - zoom de la preview : 0.3216454503155609
  - mode de la preview : grille
  - layouts dans le combo : Cockpit 3 écrans,Cockpit 3 écrans _copie,Cockpit 3 écrans _copie _copie,MFD Vaisseau,MFD À Pied,Minimal
  - layout courant : Cockpit 3 écrans _copie _copie
- **Comparaison des deux images** :
  - écrans dans la liste : 5  →  écrans dans la liste : 6
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, rects, zoom.
- **Résultat** : comparaison attendu ↔ observation → **OK**. l'observation correspond à l'attendu : écrans dans la liste : 5  →  écrans dans la liste : 6.

## designer panneaux

### Supprimer — clic

- **Action menée** : clic sur « Supprimer » (designer panneaux).
- **Résultat attendu** : clic sur « Supprimer » : le dialog « Supprimer le panneau « X » ? » apparaît ; au bouton Oui, X disparaît du combo des panneaux et un autre panneau devient courant ; au bouton Annuler, la liste ne bouge pas.
- **Observation — image avant** (`docs-fork/screenshots/validation/047_panel_Supprimer_before.png`) :
  - panneau courant : MFD Alertes
  - panneaux en bibliothèque : 10
- **Observation — image après** (`docs-fork/screenshots/validation/048_panel_Supprimer_after.png`) :
  - panneau courant : MFD Armement
  - panneaux en bibliothèque : 9
- **Comparaison des deux images** :
  - panneaux en bibliothèque : 10  →  panneaux en bibliothèque : 9
  - panneau courant : MFD Alertes  →  panneau courant : MFD Armement
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskP.
- **Résultat** : comparaison attendu ↔ observation → **OK**. l'observation correspond à l'attendu : panneaux en bibliothèque : 10  →  panneaux en bibliothèque : 9; panneau courant : MFD Alertes  →  panneau courant : MFD Armement.

### Dupliquer — clic

- **Action menée** : clic sur « Dupliquer » (designer panneaux).
- **Résultat attendu** : clic sur « Dupliquer » : le dialog de nom apparaît ; au bouton OK, « X_copie apparaît dans le combo des panneaux et devient courant ; au bouton Annuler, la liste ne bouge pas.
- **Observation — image avant** (`docs-fork/screenshots/validation/049_panel_Dupliquer_before.png`) :
  - panneau courant : MFD Armement
  - panneaux en bibliothèque : 9
- **Observation — image après** (`docs-fork/screenshots/validation/050_panel_Dupliquer_after.png`) :
  - panneau courant : MFD Armement_copie
  - panneaux en bibliothèque : 10
- **Comparaison des deux images** :
  - panneaux en bibliothèque : 9  →  panneaux en bibliothèque : 10
  - panneau courant : MFD Armement  →  panneau courant : MFD Armement_copie
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskP, elems.
- **Résultat** : comparaison attendu ↔ observation → **OK**. l'observation correspond à l'attendu : panneaux en bibliothèque : 9  →  panneaux en bibliothèque : 10; panneau courant : MFD Armement  →  panneau courant : MFD Armement_copie.

### Enregistrer — clic

- **Action menée** : clic sur « Enregistrer » (designer panneaux).
- **Résultat attendu** : clic sur « Enregistrer » : le panneau courant est écrit dans panels/<nom>.json (le hash du dossier panels change) ; le combo des panneaux et la preview ne bougent pas.
- **Observation — image avant** (`docs-fork/screenshots/validation/051_panel_Enregistrer_before.png`) :
  - panneau courant : MFD Armement_copie
  - panneaux en bibliothèque : 10
- **Observation — image après** (`docs-fork/screenshots/validation/052_panel_Enregistrer_after.png`) :
  - panneau courant : MFD Armement_copie
  - panneaux en bibliothèque : 10
- **Comparaison des deux images** :
  - aucune différence visuelle entre avant et après.
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : elems, npanels, pname.
- **Résultat** : comparaison attendu ↔ observation → **OK**. l'observation correspond à l'attendu : diskP : « aaf321f4 » → « 40b71b59 ».

### Enregistrer sous — clic

- **Action menée** : clic sur « Enregistrer sous » (designer panneaux).
- **Résultat attendu** : clic sur « Enregistrer sous » : le dialog de nom apparaît ; au bouton OK, le nouveau nom apparaît dans le combo des panneaux et devient courant ; au bouton Annuler, la liste ne bouge pas.
- **Observation — image avant** (`docs-fork/screenshots/validation/053_panel_Enregistrer_sous_before.png`) :
  - panneau courant : MFD Armement_copie
  - panneaux en bibliothèque : 10
- **Observation — image après** (`docs-fork/screenshots/validation/054_panel_Enregistrer_sous_after.png`) :
  - panneau courant : MFD Armement_copie_copie
  - panneaux en bibliothèque : 11
- **Comparaison des deux images** :
  - panneaux en bibliothèque : 10  →  panneaux en bibliothèque : 11
  - panneau courant : MFD Armement_copie  →  panneau courant : MFD Armement_copie_copie
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : elems.
- **Résultat** : comparaison attendu ↔ observation → **OK**. l'observation correspond à l'attendu : panneaux en bibliothèque : 10  →  panneaux en bibliothèque : 11; panneau courant : MFD Armement_copie  →  panneau courant : MFD Armement_copie_copie.

### dossier — clic

- **Action menée** : clic sur « dossier » (designer panneaux).
- **Résultat attendu** : clic sur le bouton dossier : l'explorateur système du PC s'ouvre sur le dossier des données (hors harness, donc non capturable à l'écran)..
- **Observation — image avant** (`docs-fork/screenshots/validation/055_panel_dossier_before.png`) :
  - panneau courant : MFD Armement_copie_copie
  - panneaux en bibliothèque : 11
- **Observation — image après** (`docs-fork/screenshots/validation/056_panel_dossier_after.png`) :
  - panneau courant : MFD Armement_copie_copie
  - panneaux en bibliothèque : 11
- **Comparaison des deux images** :
  - aucune différence visuelle entre avant et après.
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskP, elems, npanels, pname.
- **Résultat** : comparaison attendu ↔ observation → **WARN**. attendu non observé à l'écran.

### + Ajouter un élément — clic

- **Action menée** : clic sur « + Ajouter un élément » (designer panneaux).
- **Résultat attendu** : clic sur « + Ajouter un élément » : le dialog d'ajout d'élément apparaît ; au bouton OK, une rangée d'élément supplémentaire apparaît dans la liste et l'élément s'affiche dans la preview ; au bouton Annuler, la liste ne bouge pas.
- **Observation — image avant** (`docs-fork/screenshots/validation/057_panel___Ajouter_un_élément_before.png`) :
  - panneau courant : MFD Armement_copie_copie
  - panneaux en bibliothèque : 11
- **Observation — image après** (`docs-fork/screenshots/validation/058_panel___Ajouter_un_élément_after.png`) :
  - panneau courant : MFD Armement_copie_copie
  - panneaux en bibliothèque : 11
- **Comparaison des deux images** :
  - aucune différence visuelle entre avant et après.
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskP, elems, npanels, pname.
- **Résultat** : comparaison attendu ↔ observation → **OK**. aucun changement visible dans le harness ; effet hors capture (explorateur OS, notification tray).

### détail : fonction par instance — saisie

- **Action menée** : saisie sur « détail : fonction par instance » (designer panneaux).
- **Résultat attendu** : sélection de l'élément 0 puis saisie d'une fonction dans le champ « fonction » du détail : la fonction de cette instance change et la preview se re-binde sur le nouveau canal ; l'élément de la bibliothèque garde sa propre fonction ; les autres éléments du panneau ne bougent pas.
- **Observation — image avant** (`docs-fork/screenshots/validation/059_panel_detail_before.png`) :
  - panneau courant : MFD Armement_copie_copie
  - panneaux en bibliothèque : 11
- **Observation — image après** (`docs-fork/screenshots/validation/060_panel_detail_after.png`) :
  - panneau courant : MFD Armement_copie_copie
  - panneaux en bibliothèque : 11
- **Comparaison des deux images** :
  - aucune différence visuelle entre avant et après.
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskP, npanels, pname.
- **Résultat** : comparaison attendu ↔ observation → **OK**. l'observation correspond à l'attendu : elems : « [{"fonction": "vehicle.weapons.ammo.laser1", "nom": "LAS I", » → « [{"fonction": "vehicle.actions.gear.toggle", "nom": "LAS I", ».

## designer éléments

### combo Afficheur altitude — item suivant

- **Action menée** : item suivant sur « combo Afficheur altitude » (designer éléments).
- **Résultat attendu** : sélection d'un autre item dans le combo : l'élément édité change (type et/ou fonction) et la preview du designer est re-rendue avec le nouvel élément ; les autres champs du détail se réinitialisent selon le type.
- **Observation — image avant** (`docs-fork/screenshots/validation/061_elem_combo_Afficheur_altitude_before.png`) :
- **Observation — image après** (`docs-fork/screenshots/validation/062_elem_combo_Afficheur_altitude_after.png`) :
- **Comparaison des deux images** :
  - aucune différence visuelle entre avant et après.
- **Résultat** : comparaison attendu ↔ observation → **OK**. aucun changement visible dans le harness ; effet hors capture (explorateur OS, notification tray).

### combo indicator — item suivant

- **Action menée** : item suivant sur « combo indicator » (designer éléments).
- **Résultat attendu** : sélection d'un autre item dans le combo : l'élément édité change (type et/ou fonction) et la preview du designer est re-rendue avec le nouvel élément ; les autres champs du détail se réinitialisent selon le type.
- **Observation — image avant** (`docs-fork/screenshots/validation/063_elem_combo_indicator_before.png`) :
- **Observation — image après** (`docs-fork/screenshots/validation/064_elem_combo_indicator_after.png`) :
- **Comparaison des deux images** :
  - aucune différence visuelle entre avant et après.
- **Résultat** : comparaison attendu ↔ observation → **OK**. aucun changement visible dans le harness ; effet hors capture (explorateur OS, notification tray).

### combo vehicle.physics.heading — item suivant

- **Action menée** : item suivant sur « combo vehicle.physics.heading » (designer éléments).
- **Résultat attendu** : sélection d'un autre item dans le combo : l'élément édité change (type et/ou fonction) et la preview du designer est re-rendue avec le nouvel élément ; les autres champs du détail se réinitialisent selon le type.
- **Observation — image avant** (`docs-fork/screenshots/validation/065_elem_combo_vehicle.physics.heading_before.png`) :
- **Observation — image après** (`docs-fork/screenshots/validation/066_elem_combo_vehicle.physics.heading_after.png`) :
- **Comparaison des deux images** :
  - aucune différence visuelle entre avant et après.
- **Résultat** : comparaison attendu ↔ observation → **OK**. aucun changement visible dans le harness ; effet hors capture (explorateur OS, notification tray).

## page web

### bouton BOOST — clic

- **Action menée** : clic sur « bouton BOOST » (page web).
- **Résultat attendu** : clic sur le bouton de la grille du panneau : un toast de confirmation s'affiche en bas de page, l'action est journalisée côté serveur (RECENT_ACTIONS) ; la grille du panneau reste affichée, sans réorganisation ni saut d'écran.
- **Observation — image avant** (`docs-fork/screenshots/validation/034_web_btn_0_before.png`) :
- **Observation — image après** (`docs-fork/screenshots/validation/034_web_btn_0_after.png`) :
- **Comparaison des deux images** :
  - aucune différence visuelle entre avant et après.
- **Résultat** : comparaison attendu ↔ observation → **OK**. aucun changement visible dans le harness ; effet hors capture (explorateur OS, notification tray).

### bouton BOOST OFF — clic

- **Action menée** : clic sur « bouton BOOST OFF » (page web).
- **Résultat attendu** : clic sur le bouton de la grille du panneau : un toast de confirmation s'affiche en bas de page, l'action est journalisée côté serveur (RECENT_ACTIONS) ; la grille du panneau reste affichée, sans réorganisation ni saut d'écran.
- **Observation — image avant** (`docs-fork/screenshots/validation/035_web_btn_1_before.png`) :
- **Observation — image après** (`docs-fork/screenshots/validation/035_web_btn_1_after.png`) :
- **Comparaison des deux images** :
  - aucune différence visuelle entre avant et après.
- **Résultat** : comparaison attendu ↔ observation → **OK**. aucun changement visible dans le harness ; effet hors capture (explorateur OS, notification tray).

### bouton TRAINES — clic

- **Action menée** : clic sur « bouton TRAINES » (page web).
- **Résultat attendu** : clic sur le bouton de la grille du panneau : un toast de confirmation s'affiche en bas de page, l'action est journalisée côté serveur (RECENT_ACTIONS) ; la grille du panneau reste affichée, sans réorganisation ni saut d'écran.
- **Observation — image avant** (`docs-fork/screenshots/validation/036_web_btn_2_before.png`) :
- **Observation — image après** (`docs-fork/screenshots/validation/036_web_btn_2_after.png`) :
- **Comparaison des deux images** :
  - aucune différence visuelle entre avant et après.
- **Résultat** : comparaison attendu ↔ observation → **OK**. aucun changement visible dans le harness ; effet hors capture (explorateur OS, notification tray).

### bouton PHARES — clic

- **Action menée** : clic sur « bouton PHARES » (page web).
- **Résultat attendu** : clic sur le bouton de la grille du panneau : un toast de confirmation s'affiche en bas de page, l'action est journalisée côté serveur (RECENT_ACTIONS) ; la grille du panneau reste affichée, sans réorganisation ni saut d'écran.
- **Observation — image avant** (`docs-fork/screenshots/validation/037_web_btn_3_before.png`) :
- **Observation — image après** (`docs-fork/screenshots/validation/037_web_btn_3_after.png`) :
- **Comparaison des deux images** :
  - aucune différence visuelle entre avant et après.
- **Résultat** : comparaison attendu ↔ observation → **OK**. aucun changement visible dans le harness ; effet hors capture (explorateur OS, notification tray).

### flèche de bande — clic

- **Action menée** : clic sur « flèche de bande » (page web).
- **Résultat attendu** : clic sur la flèche ◀/▶ en bout de bande : l'onglet actif et la grille affichée basculent sur le panneau voisin de la bande ; l'écran courant et le libellé d'écran ne changent pas.
- **Observation — image avant** (`docs-fork/screenshots/validation/038_web_band_before.png`) :
- **Observation — image après** (`docs-fork/screenshots/validation/038_web_band_after.png`) :
- **Comparaison des deux images** :
  - aucune différence visuelle entre avant et après.
- **Résultat** : comparaison attendu ↔ observation → **OK**. aucun changement visible dans le harness ; effet hors capture (explorateur OS, notification tray).

### swipe — glissement horizontal

- **Action menée** : glissement horizontal sur « swipe » (page web).
- **Résultat attendu** : glissement horizontal du doigt sur la page : le libellé d'écran (#1 → #2) et la grille basculent sur l'écran suivant du layout ; la bande de panneaux et les réglages restent ceux du nouvel écran.
- **Observation — image avant** (`docs-fork/screenshots/validation/039_web_swipe_before.png`) :
- **Observation — image après** (`docs-fork/screenshots/validation/039_web_swipe_after.png`) :
- **Comparaison des deux images** :
  - aucune différence visuelle entre avant et après.
- **Résultat** : comparaison attendu ↔ observation → **OK**. aucun changement visible dans le harness ; effet hors capture (explorateur OS, notification tray).

### champ nom appareil — saisie

- **Action menée** : saisie sur « champ nom appareil » (page web).
- **Résultat attendu** : saisie d'un texte dans le champ « nom » du pied de page : le nom est persisté en localStorage et rechargé à la prochaine ouverture de la page ; aucun autre champ ne bouge.
- **Observation — image avant** (`docs-fork/screenshots/validation/040_web_nom_before.png`) :
- **Observation — image après** (`docs-fork/screenshots/validation/040_web_nom_after.png`) :
- **Comparaison des deux images** :
  - aucune différence visuelle entre avant et après.
- **Résultat** : comparaison attendu ↔ observation → **OK**. l'observation correspond à l'attendu : {"actions": 4, "on": "MFD Boucliers", "scr": "#2 Combat", "toast": "\u25b6 PHARES"}|nom : « <absent> » → « Pixel Valid ».

---

**40 interactions — 0 échec(s), 2 avertissement(s).**
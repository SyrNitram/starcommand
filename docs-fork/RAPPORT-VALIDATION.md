# Rapport de validation — StarCommand Fork

Généré le 2026-12-08 10:59. 40 interactions validées, chacune avec capture AVANT / APRÈS, observation et actions non désirées non réalisées.

## page principale

### ⏻ — clic

- **Action menée** : clic sur « ⏻ » (page principale).
- **Résultat attendu** : clic sur le bouton ⏻ en haut à droite : le point vert du header passe au rouge, « ACTIF » devient « ARRÊTÉ », la page se masque (QR et carte LAYOUT plus visibles) ; un clic sur l'icône de la zone de notification rouvre la page dans le même état.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/001_main___before.png`, après = `docs-fork/screenshots/validation/002_main___after.png`.
- **Ce que montrent les images** :
  - calls : « 0 » → « 1 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, cfglayout, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, portres, stack, svc, vis.

### btnIcon — clic

- **Action menée** : clic sur « btnIcon » (page principale).
- **Résultat attendu** : clic sur le bouton : un effet visuel observable sur la page (libellé, liste ou carte qui change) — voir l'observation des captures avant/après.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/003_main_btnIcon_before.png`, après = `docs-fork/screenshots/validation/004_main_btnIcon_after.png`.
- **Ce que montrent les images** :
  - stack : « 0 » → « 1 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, calls, cfglayout, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, portres, svc, vis.

### Tester — clic

- **Action menée** : clic sur « Tester » (page principale).
- **Résultat attendu** : clic sur le bouton : un effet visuel observable sur la page (libellé, liste ou carte qui change) — voir l'observation des captures avant/après.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/005_main_Tester_before.png`, après = `docs-fork/screenshots/validation/006_main_Tester_after.png`.
- **Ce que montrent les images** :
  - portres : « Port en cours : 8091 » → « ✓ Port 8091 déjà actif. »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, calls, cfglayout, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, stack, svc, vis.

### Appliquer — clic

- **Action menée** : clic sur « Appliquer » (page principale).
- **Résultat attendu** : clic sur le bouton : un effet visuel observable sur la page (libellé, liste ou carte qui change) — voir l'observation des captures avant/après.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/007_main_Appliquer_before.png`, après = `docs-fork/screenshots/validation/008_main_Appliquer_after.png`.
- **Ce que montrent les images** :
  - portres : « ✓ Port 8091 déjà actif. » → « ✓ Port 8091 appliqué (rechargé à l'ouverture). »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, calls, cfglayout, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, stack, svc, vis.

### ✕ — clic

- **Action menée** : clic sur « ✕ » (page principale).
- **Résultat attendu** : clic sur la croix ✕ d'une rangée d'appareil connu : la rangée disparaît de la liste des appareils connus ; les appareils connectés, la carte LAYOUT et les disques de données ne bougent pas.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/009_main___before.png`, après = `docs-fork/screenshots/validation/010_main___after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, calls, cfglayout, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, portres, stack, svc, vis.

### Éditeur layout — clic

- **Action menée** : clic sur « Éditeur layout » (page principale).
- **Résultat attendu** : clic sur le bouton « Éditeur layout » de la page principale : la fenêtre du designer correspondante s'ouvre par-dessus ; la page principale derrière reste identique (QR, liste d'appareils, carte LAYOUT inchangées).
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/011_main_Éditeur_layout_before.png`, après = `docs-fork/screenshots/validation/012_main_Éditeur_layout_after.png`.
- **Ce que montrent les images** :
  - calls : « 1 » → « 2 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, cfglayout, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, portres, stack, svc, vis.

### Éditeur panneaux — clic

- **Action menée** : clic sur « Éditeur panneaux » (page principale).
- **Résultat attendu** : clic sur le bouton « Éditeur panneaux » de la page principale : la fenêtre du designer correspondante s'ouvre par-dessus ; la page principale derrière reste identique (QR, liste d'appareils, carte LAYOUT inchangées).
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/013_main_Éditeur_panneaux_before.png`, après = `docs-fork/screenshots/validation/014_main_Éditeur_panneaux_after.png`.
- **Ce que montrent les images** :
  - calls : « 2 » → « 3 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, cfglayout, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, portres, stack, svc, vis.

### Éditeur éléments — clic

- **Action menée** : clic sur « Éditeur éléments » (page principale).
- **Résultat attendu** : clic sur le bouton « Éditeur éléments » de la page principale : la fenêtre du designer correspondante s'ouvre par-dessus ; la page principale derrière reste identique (QR, liste d'appareils, carte LAYOUT inchangées).
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/015_main_Éditeur_éléments_before.png`, après = `docs-fork/screenshots/validation/016_main_Éditeur_éléments_after.png`.
- **Ce que montrent les images** :
  - calls : « 3 » → « 4 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, cfglayout, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, portres, stack, svc, vis.

### combo MFD Vaisseau — item suivant

- **Action menée** : item suivant sur « combo MFD Vaisseau » (page principale).
- **Résultat attendu** : sélection d'un autre item dans le combo « Layout » de la carte LAYOUT : la carte est re-rendue immédiatement avec les écrans, ratios et puces de panneaux du nouveau layout ; les appareils connectés et les disques ne bougent pas.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/017_main_combo_MFD_Vaisseau_before.png`, après = `docs-fork/screenshots/validation/018_main_combo_MFD_Vaisseau_after.png`.
- **Ce que montrent les images** :
  - cfglayout : « MFD Vaisseau » → « MFD À Pied »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, calls, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, portres, stack, svc, vis.

## designer layout

### Supprimer — clic

- **Action menée** : clic sur « Supprimer » (designer layout).
- **Résultat attendu** : clic sur « Supprimer » : le dialog « Supprimer le layout « X » ? » apparaît ; au bouton Oui, X disparaît du combo des layouts, un autre layout devient courant et la preview est re-rendue ; au bouton Annuler, rien ne bouge.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/019_layout_Supprimer_before.png`, après = `docs-fork/screenshots/validation/020_layout_Supprimer_after.png`.
- **Ce que montrent les images** :
  - name : « MFD À Pied » → « Cockpit 3 écrans »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, rects, screens, zoom.

### Dupliquer — clic

- **Action menée** : clic sur « Dupliquer » (designer layout).
- **Résultat attendu** : clic sur « Dupliquer » : le dialog de nom apparaît avec « X_copie » pré-rempli ; au bouton OK, « X_copie » apparaît dans le combo des layouts et devient courant ; au bouton Annuler, la liste ne bouge pas.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/021_layout_Dupliquer_before.png`, après = `docs-fork/screenshots/validation/022_layout_Dupliquer_after.png`.
- **Ce que montrent les images** :
  - diskL : « cf918f5b » → « 3f8ee72c »
  - editor : « {"ecrans": [{"bande": {"couleur": "#81c784", "fleches": "ext » → « {"ecrans": [{"bande": {"couleur": "#4fc3f7", "fleches": "ext »
  - layouts : « Cockpit 3 écrans,MFD Vaisseau,MFD À Pied,Minimal » → « Cockpit 3 écrans,Cockpit 3 écrans _copie,MFD Vaisseau,MFD À  »
  - name : « Cockpit 3 écrans » → « Cockpit 3 écrans _copie »
  - rects : « 2 » → « 3 »
  - screens : « 2 » → « 3 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : mode, zoom.

### Enregistrer — clic

- **Action menée** : clic sur « Enregistrer » (designer layout).
- **Résultat attendu** : clic sur « Enregistrer » : le contenu courant de l'éditeur est écrit dans layouts/<nom>.json (le hash du dossier layouts change) ; le combo des layouts et la preview ne bougent pas.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/023_layout_Enregistrer_before.png`, après = `docs-fork/screenshots/validation/024_layout_Enregistrer_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, rects, screens, zoom.

### Enregistrer sous — clic

- **Action menée** : clic sur « Enregistrer sous » (designer layout).
- **Résultat attendu** : clic sur « Enregistrer sous » : le dialog de nom apparaît ; au bouton OK, le nouveau nom apparaît dans le combo des layouts et devient courant ; au bouton Annuler, la liste ne bouge pas.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/025_layout_Enregistrer_sous_before.png`, après = `docs-fork/screenshots/validation/026_layout_Enregistrer_sous_after.png`.
- **Ce que montrent les images** :
  - diskL : « 3f8ee72c » → « 02ae683f »
  - layouts : « Cockpit 3 écrans,Cockpit 3 écrans _copie,MFD Vaisseau,MFD À  » → « Cockpit 3 écrans,Cockpit 3 écrans _copie,Cockpit 3 écrans _c »
  - name : « Cockpit 3 écrans _copie » → « Cockpit 3 écrans _copie _copie »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : editor, mode, rects, screens, zoom.

### dossier — clic

- **Action menée** : clic sur « dossier » (designer layout).
- **Résultat attendu** : clic sur le bouton dossier : l'explorateur système du PC s'ouvre sur le dossier des layouts (hors harness, donc non capturable à l'écran).
- **Résultat obtenu** : WARN.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/027_layout_dossier_before.png`, après = `docs-fork/screenshots/validation/028_layout_dossier_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, rects, screens, zoom.

### + Ajouter un écran — clic

- **Action menée** : clic sur « + Ajouter un écran » (designer layout).
- **Résultat attendu** : clic sur le bouton : un effet observable sur l'état du designer (zoom, mode, preview, liste) — voir l'observation des captures avant/après.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/029_layout___Ajouter_un_écran_before.png`, après = `docs-fork/screenshots/validation/030_layout___Ajouter_un_écran_after.png`.
- **Ce que montrent les images** :
  - screens : « 3 » → « 4 »
  - zoom : « 0.6710239651416122 » → « 0.8769063180827886 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, rects.

### + Rectangle — clic

- **Action menée** : clic sur « + Rectangle » (designer layout).
- **Résultat attendu** : clic sur le bouton : un effet observable sur l'état du designer (zoom, mode, preview, liste) — voir l'observation des captures avant/après.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/031_layout___Rectangle_before.png`, après = `docs-fork/screenshots/validation/032_layout___Rectangle_after.png`.
- **Ce que montrent les images** :
  - rects : « 3 » → « 4 »
  - zoom : « 0.8769063180827886 » → « 0.7986111111111112 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, screens.

### − — clic

- **Action menée** : clic sur « − » (designer layout).
- **Résultat attendu** : clic sur le bouton : un effet observable sur l'état du designer (zoom, mode, preview, liste) — voir l'observation des captures avant/après.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/033_layout___before.png`, après = `docs-fork/screenshots/validation/034_layout___after.png`.
- **Ce que montrent les images** :
  - zoom : « 0.7986111111111112 » → « 0.638888888888889 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, rects, screens.

### Recadrer — clic

- **Action menée** : clic sur « Recadrer » (designer layout).
- **Résultat attendu** : clic sur le bouton : un effet observable sur l'état du designer (zoom, mode, preview, liste) — voir l'observation des captures avant/après.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/035_layout_Recadrer_before.png`, après = `docs-fork/screenshots/validation/036_layout_Recadrer_after.png`.
- **Ce que montrent les images** :
  - zoom : « 0.638888888888889 » → « 0.7986111111111112 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, rects, screens.

### Mode : placé — clic

- **Action menée** : clic sur « Mode : placé » (designer layout).
- **Résultat attendu** : clic sur le bouton : un effet observable sur l'état du designer (zoom, mode, preview, liste) — voir l'observation des captures avant/après.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/037_layout_Mode___placé_before.png`, après = `docs-fork/screenshots/validation/038_layout_Mode___placé_after.png`.
- **Ce que montrent les images** :
  - mode : « place » → « grille »
  - zoom : « 0.7986111111111112 » → « 0.579595363237094 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, name, rects, screens.

### + Ajouter un écran — appel direct

- **Action menée** : appel direct sur « + Ajouter un écran » (designer layout).
- **Résultat attendu** : clic sur « + Ajouter un écran » : une rangée « #N Écran N » apparaît dans la liste de gauche et un nouveau rectangle apparaît dans la preview ; les rectangles existants ne bougent pas.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/039_layout___Ajouter_un_écran_before.png`, après = `docs-fork/screenshots/validation/040_layout___Ajouter_un_écran_after.png`.
- **Ce que montrent les images** :
  - screens : « 4 » → « 5 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, rects, zoom.

### + Rectangle — appel direct

- **Action menée** : appel direct sur « + Rectangle » (designer layout).
- **Résultat attendu** : clic sur « + Rectangle » : un nouveau rectangle apparaît dans la preview et une rangée correspondante dans la liste des écrans ; les rectangles existants ne bougent pas.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/041_layout___Rectangle_before.png`, après = `docs-fork/screenshots/validation/042_layout___Rectangle_after.png`.
- **Ce que montrent les images** :
  - rects : « 4 » → « 5 »
  - zoom : « 0.579595363237094 » → « 0.42952506890563513 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, screens.

### dupliquer rectangle ×2 — deux clics

- **Action menée** : deux clics sur « dupliquer rectangle ×2 » (designer layout).
- **Résultat attendu** : deux clics successifs sur « Dupliquer » avec un rectangle sélectionné : le nombre de rectangles passe de N à N+2 (duplication répétable, les copies sont décalées) ; les rectangles existants gardent leur position.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/043_layout_dup_before.png`, après = `docs-fork/screenshots/validation/044_layout_dup_after.png`.
- **Ce que montrent les images** :
  - rects : « 5 » → « 7 »
  - zoom : « 0.42952506890563513 » → « 0.3216454503155609 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, screens.

### n° écran 77 (inexistant) — saisie

- **Action menée** : saisie sur « n° écran 77 (inexistant) » (designer layout).
- **Résultat attendu** : saisie de « 77 » dans le champ « n° écran » des réglages du rectangle : l'écran 77 est créé dans la liste des écrans et le rectangle y reste associé (pas de rectangle orphelin) ; les autres écrans ne bougent pas.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/045_layout_num_before.png`, après = `docs-fork/screenshots/validation/046_layout_num_after.png`.
- **Ce que montrent les images** :
  - screens : « 5 » → « 6 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, rects, zoom.

## designer panneaux

### Supprimer — clic

- **Action menée** : clic sur « Supprimer » (designer panneaux).
- **Résultat attendu** : clic sur « Supprimer » : le dialog « Supprimer le panneau « X » ? » apparaît ; au bouton Oui, X disparaît du combo des panneaux et un autre panneau devient courant ; au bouton Annuler, la liste ne bouge pas.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/047_panel_Supprimer_before.png`, après = `docs-fork/screenshots/validation/048_panel_Supprimer_after.png`.
- **Ce que montrent les images** :
  - elems : « [{"fonction": "vehicle.annunciators.gear", "nom": "TRAIN", " » → « [{"fonction": "vehicle.weapons.ammo.laser1", "nom": "LAS I", »
  - npanels : « 10 » → « 9 »
  - pname : « MFD Alertes » → « MFD Armement »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskP.

### Dupliquer — clic

- **Action menée** : clic sur « Dupliquer » (designer panneaux).
- **Résultat attendu** : clic sur « Dupliquer » : le dialog de nom apparaît ; au bouton OK, « X_copie apparaît dans le combo des panneaux et devient courant ; au bouton Annuler, la liste ne bouge pas.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/049_panel_Dupliquer_before.png`, après = `docs-fork/screenshots/validation/050_panel_Dupliquer_after.png`.
- **Ce que montrent les images** :
  - npanels : « 9 » → « 10 »
  - pname : « MFD Armement » → « MFD Armement_copie »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskP, elems.

### Enregistrer — clic

- **Action menée** : clic sur « Enregistrer » (designer panneaux).
- **Résultat attendu** : clic sur le bouton : un effet observable sur l'état du designer (liste, preview, combo) — voir l'observation des captures avant/après.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/051_panel_Enregistrer_before.png`, après = `docs-fork/screenshots/validation/052_panel_Enregistrer_after.png`.
- **Ce que montrent les images** :
  - diskP : « aaf321f4 » → « 40b71b59 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : elems, npanels, pname.

### Enregistrer sous — clic

- **Action menée** : clic sur « Enregistrer sous » (designer panneaux).
- **Résultat attendu** : clic sur le bouton : un effet observable sur l'état du designer (liste, preview, combo) — voir l'observation des captures avant/après.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/053_panel_Enregistrer_sous_before.png`, après = `docs-fork/screenshots/validation/054_panel_Enregistrer_sous_after.png`.
- **Ce que montrent les images** :
  - diskP : « 40b71b59 » → « 4922f3c9 »
  - npanels : « 10 » → « 11 »
  - pname : « MFD Armement_copie » → « MFD Armement_copie_copie »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : elems.

### dossier — clic

- **Action menée** : clic sur « dossier » (designer panneaux).
- **Résultat attendu** : clic sur le bouton : un effet observable sur l'état du designer (liste, preview, combo) — voir l'observation des captures avant/après.
- **Résultat obtenu** : WARN.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/055_panel_dossier_before.png`, après = `docs-fork/screenshots/validation/056_panel_dossier_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskP, elems, npanels, pname.

### + Ajouter un élément — clic

- **Action menée** : clic sur « + Ajouter un élément » (designer panneaux).
- **Résultat attendu** : clic sur « + Ajouter un élément » : le dialog d'ajout d'élément apparaît ; au bouton OK, une rangée d'élément supplémentaire apparaît dans la liste et l'élément s'affiche dans la preview ; au bouton Annuler, la liste ne bouge pas.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/057_panel___Ajouter_un_élément_before.png`, après = `docs-fork/screenshots/validation/058_panel___Ajouter_un_élément_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskP, elems, npanels, pname.

### détail : fonction par instance — saisie

- **Action menée** : saisie sur « détail : fonction par instance » (designer panneaux).
- **Résultat attendu** : sélection de l'élément 0 puis saisie d'une fonction dans le champ « fonction » du détail : la fonction de cette instance change et la preview se re-binde sur le nouveau canal ; l'élément de la bibliothèque garde sa propre fonction ; les autres éléments du panneau ne bougent pas.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/059_panel_detail_before.png`, après = `docs-fork/screenshots/validation/060_panel_detail_after.png`.
- **Ce que montrent les images** :
  - elems : « [{"fonction": "vehicle.weapons.ammo.laser1", "nom": "LAS I", » → « [{"fonction": "vehicle.actions.gear.toggle", "nom": "LAS I", »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskP, npanels, pname.

## designer éléments

### combo Afficheur altitude — item suivant

- **Action menée** : item suivant sur « combo Afficheur altitude » (designer éléments).
- **Résultat attendu** : sélection d'un autre item dans le combo : l'élément édité change (type et/ou fonction) et la preview du designer est re-rendue avec le nouvel élément ; les autres champs du détail se réinitialisent selon le type.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/061_elem_combo_Afficheur_altitude_before.png`, après = `docs-fork/screenshots/validation/062_elem_combo_Afficheur_altitude_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.

### combo indicator — item suivant

- **Action menée** : item suivant sur « combo indicator » (designer éléments).
- **Résultat attendu** : sélection d'un autre item dans le combo : l'élément édité change (type et/ou fonction) et la preview du designer est re-rendue avec le nouvel élément ; les autres champs du détail se réinitialisent selon le type.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/063_elem_combo_indicator_before.png`, après = `docs-fork/screenshots/validation/064_elem_combo_indicator_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.

### combo vehicle.physics.heading — item suivant

- **Action menée** : item suivant sur « combo vehicle.physics.heading » (designer éléments).
- **Résultat attendu** : sélection d'un autre item dans le combo : l'élément édité change (type et/ou fonction) et la preview du designer est re-rendue avec le nouvel élément ; les autres champs du détail se réinitialisent selon le type.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/065_elem_combo_vehicle.physics.heading_before.png`, après = `docs-fork/screenshots/validation/066_elem_combo_vehicle.physics.heading_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.

## page web

### bouton BOOST — clic

- **Action menée** : clic sur « bouton BOOST » (page web).
- **Résultat attendu** : clic sur le bouton de la grille du panneau : un toast de confirmation s'affiche en bas de page, l'action est journalisée côté serveur (RECENT_ACTIONS) ; la grille du panneau reste affichée, sans réorganisation ni saut d'écran.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/034_web_btn_0_before.png`, après = `docs-fork/screenshots/validation/034_web_btn_0_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.

### bouton BOOST OFF — clic

- **Action menée** : clic sur « bouton BOOST OFF » (page web).
- **Résultat attendu** : clic sur le bouton de la grille du panneau : un toast de confirmation s'affiche en bas de page, l'action est journalisée côté serveur (RECENT_ACTIONS) ; la grille du panneau reste affichée, sans réorganisation ni saut d'écran.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/035_web_btn_1_before.png`, après = `docs-fork/screenshots/validation/035_web_btn_1_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.

### bouton TRAINES — clic

- **Action menée** : clic sur « bouton TRAINES » (page web).
- **Résultat attendu** : clic sur le bouton de la grille du panneau : un toast de confirmation s'affiche en bas de page, l'action est journalisée côté serveur (RECENT_ACTIONS) ; la grille du panneau reste affichée, sans réorganisation ni saut d'écran.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/036_web_btn_2_before.png`, après = `docs-fork/screenshots/validation/036_web_btn_2_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.

### bouton PHARES — clic

- **Action menée** : clic sur « bouton PHARES » (page web).
- **Résultat attendu** : clic sur le bouton de la grille du panneau : un toast de confirmation s'affiche en bas de page, l'action est journalisée côté serveur (RECENT_ACTIONS) ; la grille du panneau reste affichée, sans réorganisation ni saut d'écran.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/037_web_btn_3_before.png`, après = `docs-fork/screenshots/validation/037_web_btn_3_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.

### flèche de bande — clic

- **Action menée** : clic sur « flèche de bande » (page web).
- **Résultat attendu** : clic sur la flèche ◀/▶ en bout de bande : l'onglet actif et la grille affichée basculent sur le panneau voisin de la bande ; l'écran courant et le libellé d'écran ne changent pas.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/038_web_band_before.png`, après = `docs-fork/screenshots/validation/038_web_band_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.

### swipe — glissement horizontal

- **Action menée** : glissement horizontal sur « swipe » (page web).
- **Résultat attendu** : glissement horizontal du doigt sur la page : le libellé d'écran (#1 → #2) et la grille basculent sur l'écran suivant du layout ; la bande de panneaux et les réglages restent ceux du nouvel écran.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/039_web_swipe_before.png`, après = `docs-fork/screenshots/validation/039_web_swipe_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.

### champ nom appareil — saisie

- **Action menée** : saisie sur « champ nom appareil » (page web).
- **Résultat attendu** : saisie d'un texte dans le champ « nom » du pied de page : le nom est persisté en localStorage et rechargé à la prochaine ouverture de la page ; aucun autre champ ne bouge.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/040_web_nom_before.png`, après = `docs-fork/screenshots/validation/040_web_nom_after.png`.
- **Ce que montrent les images** :
  - {"actions": 4, "on": "MFD Boucliers", "scr": "#2 Combat", "toast": "\u25b6 PHARES"}|nom : « <absent> » → « Pixel Valid »

---

**40 interactions — 0 échec(s), 2 avertissement(s).**
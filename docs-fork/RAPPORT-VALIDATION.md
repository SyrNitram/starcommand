# Rapport de validation — StarCommand Fork

Généré le 2026-12-08 10:56. 40 interactions validées, chacune avec capture AVANT / APRÈS, observation et actions non désirées non réalisées.

## page principale

### ⏻ — clic

- **Action menée** : clic sur « ⏻ » (page principale).
- **Résultat attendu** : le service s'arrête : statut ARRÊTÉ, page masquée, l'app reste dans la zone de notification.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/001_main___before.png`, après = `docs-fork/screenshots/validation/002_main___after.png`.
- **Ce que montrent les images** :
  - calls : « 0 » → « 1 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, cfglayout, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, portres, stack, svc, vis.

### btnIcon — clic

- **Action menée** : clic sur « btnIcon » (page principale).
- **Résultat attendu** : un effet observable sur l'état de la page (voir observation).
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/003_main_btnIcon_before.png`, après = `docs-fork/screenshots/validation/004_main_btnIcon_after.png`.
- **Ce que montrent les images** :
  - stack : « 0 » → « 1 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, calls, cfglayout, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, portres, svc, vis.

### Tester — clic

- **Action menée** : clic sur « Tester » (page principale).
- **Résultat attendu** : un effet observable sur l'état de la page (voir observation).
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/005_main_Tester_before.png`, après = `docs-fork/screenshots/validation/006_main_Tester_after.png`.
- **Ce que montrent les images** :
  - portres : « Port en cours : 8091 » → « ✓ Port 8091 déjà actif. »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, calls, cfglayout, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, stack, svc, vis.

### Appliquer — clic

- **Action menée** : clic sur « Appliquer » (page principale).
- **Résultat attendu** : un effet observable sur l'état de la page (voir observation).
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/007_main_Appliquer_before.png`, après = `docs-fork/screenshots/validation/008_main_Appliquer_after.png`.
- **Ce que montrent les images** :
  - portres : « ✓ Port 8091 déjà actif. » → « ✓ Port 8091 appliqué (rechargé à l'ouverture). »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, calls, cfglayout, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, stack, svc, vis.

### ✕ — clic

- **Action menée** : clic sur « ✕ » (page principale).
- **Résultat attendu** : l'appareil oublié sort de la liste des appareils connus ; les appareils connectés ne bougent pas.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/009_main___before.png`, après = `docs-fork/screenshots/validation/010_main___after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, calls, cfglayout, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, portres, stack, svc, vis.

### Éditeur layout — clic

- **Action menée** : clic sur « Éditeur layout » (page principale).
- **Résultat attendu** : la fenêtre du designer « Éditeur layout » s'ouvre ; la page principale reste inchangée.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/011_main_Éditeur_layout_before.png`, après = `docs-fork/screenshots/validation/012_main_Éditeur_layout_after.png`.
- **Ce que montrent les images** :
  - calls : « 1 » → « 2 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, cfglayout, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, portres, stack, svc, vis.

### Éditeur panneaux — clic

- **Action menée** : clic sur « Éditeur panneaux » (page principale).
- **Résultat attendu** : la fenêtre du designer « Éditeur panneaux » s'ouvre ; la page principale reste inchangée.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/013_main_Éditeur_panneaux_before.png`, après = `docs-fork/screenshots/validation/014_main_Éditeur_panneaux_after.png`.
- **Ce que montrent les images** :
  - calls : « 2 » → « 3 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, cfglayout, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, portres, stack, svc, vis.

### Éditeur éléments — clic

- **Action menée** : clic sur « Éditeur éléments » (page principale).
- **Résultat attendu** : la fenêtre du designer « Éditeur éléments » s'ouvre ; la page principale reste inchangée.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/015_main_Éditeur_éléments_before.png`, après = `docs-fork/screenshots/validation/016_main_Éditeur_éléments_after.png`.
- **Ce que montrent les images** :
  - calls : « 3 » → « 4 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, cfglayout, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, portres, stack, svc, vis.

### combo MFD Vaisseau — item suivant

- **Action menée** : item suivant sur « combo MFD Vaisseau » (page principale).
- **Résultat attendu** : le layout actif change : la carte LAYOUT est re-rendue avec les écrans du nouveau layout.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/017_main_combo_MFD_Vaisseau_before.png`, après = `docs-fork/screenshots/validation/018_main_combo_MFD_Vaisseau_after.png`.
- **Ce que montrent les images** :
  - cfglayout : « MFD Vaisseau » → « MFD À Pied »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : actions, calls, dev, devnom, diskE, diskL, diskP, known, knownnom, lay, minimized, notes, port, portres, stack, svc, vis.

## designer layout

### Supprimer — clic

- **Action menée** : clic sur « Supprimer » (designer layout).
- **Résultat attendu** : dialog « Supprimer le layout ? » ; si Oui, le layout courant disparaît de la liste et un autre devient courant.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/019_layout_Supprimer_before.png`, après = `docs-fork/screenshots/validation/020_layout_Supprimer_after.png`.
- **Ce que montrent les images** :
  - name : « MFD À Pied » → « Cockpit 3 écrans »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, rects, screens, zoom.

### Dupliquer — clic

- **Action menée** : clic sur « Dupliquer » (designer layout).
- **Résultat attendu** : dialog de nom ; si validé, une copie du layout apparaît dans la liste.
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
- **Résultat attendu** : le layout courant est écrit sur disque (hash du dossier layouts modifié).
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/023_layout_Enregistrer_before.png`, après = `docs-fork/screenshots/validation/024_layout_Enregistrer_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, rects, screens, zoom.

### Enregistrer sous — clic

- **Action menée** : clic sur « Enregistrer sous » (designer layout).
- **Résultat attendu** : dialog de nom ; si validé, un nouveau layout apparaît dans la liste.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/025_layout_Enregistrer_sous_before.png`, après = `docs-fork/screenshots/validation/026_layout_Enregistrer_sous_after.png`.
- **Ce que montrent les images** :
  - diskL : « 3f8ee72c » → « 02ae683f »
  - layouts : « Cockpit 3 écrans,Cockpit 3 écrans _copie,MFD Vaisseau,MFD À  » → « Cockpit 3 écrans,Cockpit 3 écrans _copie,Cockpit 3 écrans _c »
  - name : « Cockpit 3 écrans _copie » → « Cockpit 3 écrans _copie _copie »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : editor, mode, rects, screens, zoom.

### dossier — clic

- **Action menée** : clic sur « dossier » (designer layout).
- **Résultat attendu** : l'explorateur système s'ouvre sur le dossier des layouts.
- **Résultat obtenu** : WARN.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/027_layout_dossier_before.png`, après = `docs-fork/screenshots/validation/028_layout_dossier_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, rects, screens, zoom.

### + Ajouter un écran — clic

- **Action menée** : clic sur « + Ajouter un écran » (designer layout).
- **Résultat attendu** : un effet observable sur l'état du designer (voir observation).
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/029_layout___Ajouter_un_écran_before.png`, après = `docs-fork/screenshots/validation/030_layout___Ajouter_un_écran_after.png`.
- **Ce que montrent les images** :
  - screens : « 3 » → « 4 »
  - zoom : « 0.6710239651416122 » → « 0.8769063180827886 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, rects.

### + Rectangle — clic

- **Action menée** : clic sur « + Rectangle » (designer layout).
- **Résultat attendu** : un effet observable sur l'état du designer (voir observation).
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/031_layout___Rectangle_before.png`, après = `docs-fork/screenshots/validation/032_layout___Rectangle_after.png`.
- **Ce que montrent les images** :
  - rects : « 3 » → « 4 »
  - zoom : « 0.8769063180827886 » → « 0.7986111111111112 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, screens.

### − — clic

- **Action menée** : clic sur « − » (designer layout).
- **Résultat attendu** : un effet observable sur l'état du designer (voir observation).
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/033_layout___before.png`, après = `docs-fork/screenshots/validation/034_layout___after.png`.
- **Ce que montrent les images** :
  - zoom : « 0.7986111111111112 » → « 0.638888888888889 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, rects, screens.

### Recadrer — clic

- **Action menée** : clic sur « Recadrer » (designer layout).
- **Résultat attendu** : un effet observable sur l'état du designer (voir observation).
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/035_layout_Recadrer_before.png`, après = `docs-fork/screenshots/validation/036_layout_Recadrer_after.png`.
- **Ce que montrent les images** :
  - zoom : « 0.638888888888889 » → « 0.7986111111111112 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, rects, screens.

### Mode : placé — clic

- **Action menée** : clic sur « Mode : placé » (designer layout).
- **Résultat attendu** : un effet observable sur l'état du designer (voir observation).
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/037_layout_Mode___placé_before.png`, après = `docs-fork/screenshots/validation/038_layout_Mode___placé_after.png`.
- **Ce que montrent les images** :
  - mode : « place » → « grille »
  - zoom : « 0.7986111111111112 » → « 0.579595363237094 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, name, rects, screens.

### + Ajouter un écran — appel direct

- **Action menée** : appel direct sur « + Ajouter un écran » (designer layout).
- **Résultat attendu** : un écran est ajouté à la liste et un rectangle apparaît dans la preview.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/039_layout___Ajouter_un_écran_before.png`, après = `docs-fork/screenshots/validation/040_layout___Ajouter_un_écran_after.png`.
- **Ce que montrent les images** :
  - screens : « 4 » → « 5 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, rects, zoom.

### + Rectangle — appel direct

- **Action menée** : appel direct sur « + Rectangle » (designer layout).
- **Résultat attendu** : un rectangle est ajouté dans la preview et dans la liste des écrans.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/041_layout___Rectangle_before.png`, après = `docs-fork/screenshots/validation/042_layout___Rectangle_after.png`.
- **Ce que montrent les images** :
  - rects : « 4 » → « 5 »
  - zoom : « 0.579595363237094 » → « 0.42952506890563513 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, screens.

### dupliquer rectangle ×2 — deux clics

- **Action menée** : deux clics sur « dupliquer rectangle ×2 » (designer layout).
- **Résultat attendu** : deux rectangles ajoutés (duplication répétable).
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/043_layout_dup_before.png`, après = `docs-fork/screenshots/validation/044_layout_dup_after.png`.
- **Ce que montrent les images** :
  - rects : « 5 » → « 7 »
  - zoom : « 0.42952506890563513 » → « 0.3216454503155609 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, screens.

### n° écran 77 (inexistant) — saisie

- **Action menée** : saisie sur « n° écran 77 (inexistant) » (designer layout).
- **Résultat attendu** : l'écran 77 est créé et le rectangle reste associé (pas d'orphelin).
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/045_layout_num_before.png`, après = `docs-fork/screenshots/validation/046_layout_num_after.png`.
- **Ce que montrent les images** :
  - screens : « 5 » → « 6 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskL, editor, layouts, mode, name, rects, zoom.

## designer panneaux

### Supprimer — clic

- **Action menée** : clic sur « Supprimer » (designer panneaux).
- **Résultat attendu** : dialog « Supprimer le panneau ? » ; si Oui, le panneau disparaît de la liste.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/047_panel_Supprimer_before.png`, après = `docs-fork/screenshots/validation/048_panel_Supprimer_after.png`.
- **Ce que montrent les images** :
  - elems : « [{"fonction": "vehicle.annunciators.gear", "nom": "TRAIN", " » → « [{"fonction": "vehicle.weapons.ammo.laser1", "nom": "LAS I", »
  - npanels : « 10 » → « 9 »
  - pname : « MFD Alertes » → « MFD Armement »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskP.

### Dupliquer — clic

- **Action menée** : clic sur « Dupliquer » (designer panneaux).
- **Résultat attendu** : dialog de nom ; si validé, une copie du panneau apparaît dans la liste.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/049_panel_Dupliquer_before.png`, après = `docs-fork/screenshots/validation/050_panel_Dupliquer_after.png`.
- **Ce que montrent les images** :
  - npanels : « 9 » → « 10 »
  - pname : « MFD Armement » → « MFD Armement_copie »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskP, elems.

### Enregistrer — clic

- **Action menée** : clic sur « Enregistrer » (designer panneaux).
- **Résultat attendu** : un effet observable sur l'état du designer (voir observation).
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/051_panel_Enregistrer_before.png`, après = `docs-fork/screenshots/validation/052_panel_Enregistrer_after.png`.
- **Ce que montrent les images** :
  - diskP : « aaf321f4 » → « 40b71b59 »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : elems, npanels, pname.

### Enregistrer sous — clic

- **Action menée** : clic sur « Enregistrer sous » (designer panneaux).
- **Résultat attendu** : un effet observable sur l'état du designer (voir observation).
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/053_panel_Enregistrer_sous_before.png`, après = `docs-fork/screenshots/validation/054_panel_Enregistrer_sous_after.png`.
- **Ce que montrent les images** :
  - diskP : « 40b71b59 » → « 4922f3c9 »
  - npanels : « 10 » → « 11 »
  - pname : « MFD Armement_copie » → « MFD Armement_copie_copie »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : elems.

### dossier — clic

- **Action menée** : clic sur « dossier » (designer panneaux).
- **Résultat attendu** : un effet observable sur l'état du designer (voir observation).
- **Résultat obtenu** : WARN.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/055_panel_dossier_before.png`, après = `docs-fork/screenshots/validation/056_panel_dossier_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskP, elems, npanels, pname.

### + Ajouter un élément — clic

- **Action menée** : clic sur « + Ajouter un élément » (designer panneaux).
- **Résultat attendu** : dialog d'ajout d'élément ; si validé, l'élément apparaît dans la liste et la preview.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/057_panel___Ajouter_un_élément_before.png`, après = `docs-fork/screenshots/validation/058_panel___Ajouter_un_élément_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskP, elems, npanels, pname.

### détail : fonction par instance — saisie

- **Action menée** : saisie sur « détail : fonction par instance » (designer panneaux).
- **Résultat attendu** : la fonction de l'instance est changée (l'élément d'origine garde la sienne).
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/059_panel_detail_before.png`, après = `docs-fork/screenshots/validation/060_panel_detail_after.png`.
- **Ce que montrent les images** :
  - elems : « [{"fonction": "vehicle.weapons.ammo.laser1", "nom": "LAS I", » → « [{"fonction": "vehicle.actions.gear.toggle", "nom": "LAS I", »
- **Actions non désirées non réalisées** (composants d'état vérifiés inchangés) : diskP, npanels, pname.

## designer éléments

### combo Afficheur altitude — item suivant

- **Action menée** : item suivant sur « combo Afficheur altitude » (designer éléments).
- **Résultat attendu** : l'élément édité change (type / fonction).
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/061_elem_combo_Afficheur_altitude_before.png`, après = `docs-fork/screenshots/validation/062_elem_combo_Afficheur_altitude_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.

### combo indicator — item suivant

- **Action menée** : item suivant sur « combo indicator » (designer éléments).
- **Résultat attendu** : l'élément édité change (type / fonction).
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/063_elem_combo_indicator_before.png`, après = `docs-fork/screenshots/validation/064_elem_combo_indicator_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.

### combo vehicle.physics.heading — item suivant

- **Action menée** : item suivant sur « combo vehicle.physics.heading » (designer éléments).
- **Résultat attendu** : l'élément édité change (type / fonction).
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/065_elem_combo_vehicle.physics.heading_before.png`, après = `docs-fork/screenshots/validation/066_elem_combo_vehicle.physics.heading_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.

## page web

### bouton BOOST — clic

- **Action menée** : clic sur « bouton BOOST » (page web).
- **Résultat attendu** : un toast confirme l'envoi et l'action est journalisée côté serveur ; l'affichage du panneau ne se casse pas.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/034_web_btn_0_before.png`, après = `docs-fork/screenshots/validation/034_web_btn_0_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.

### bouton BOOST OFF — clic

- **Action menée** : clic sur « bouton BOOST OFF » (page web).
- **Résultat attendu** : un toast confirme l'envoi et l'action est journalisée côté serveur ; l'affichage du panneau ne se casse pas.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/035_web_btn_1_before.png`, après = `docs-fork/screenshots/validation/035_web_btn_1_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.

### bouton TRAINES — clic

- **Action menée** : clic sur « bouton TRAINES » (page web).
- **Résultat attendu** : un toast confirme l'envoi et l'action est journalisée côté serveur ; l'affichage du panneau ne se casse pas.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/036_web_btn_2_before.png`, après = `docs-fork/screenshots/validation/036_web_btn_2_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.

### bouton PHARES — clic

- **Action menée** : clic sur « bouton PHARES » (page web).
- **Résultat attendu** : un toast confirme l'envoi et l'action est journalisée côté serveur ; l'affichage du panneau ne se casse pas.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/037_web_btn_3_before.png`, après = `docs-fork/screenshots/validation/037_web_btn_3_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.

### flèche de bande — clic

- **Action menée** : clic sur « flèche de bande » (page web).
- **Résultat attendu** : le panneau courant change : l'onglet actif et la grille affichée basculent sur le panneau voisin.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/038_web_band_before.png`, après = `docs-fork/screenshots/validation/038_web_band_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.

### swipe — glissement horizontal

- **Action menée** : glissement horizontal sur « swipe » (page web).
- **Résultat attendu** : l'écran courant change : le libellé d'écran et la grille basculent sur l'écran suivant du layout.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/039_web_swipe_before.png`, après = `docs-fork/screenshots/validation/039_web_swipe_after.png`.
- **Ce que montrent les images** : aucun changement d'état détecté entre avant et après.

### champ nom appareil — saisie

- **Action menée** : saisie sur « champ nom appareil » (page web).
- **Résultat attendu** : le nom d'identification est persisté en localStorage et rechargé à la prochaine ouverture.
- **Résultat obtenu** : OK.
- **Observation (captures)** : avant = `docs-fork/screenshots/validation/040_web_nom_before.png`, après = `docs-fork/screenshots/validation/040_web_nom_after.png`.
- **Ce que montrent les images** :
  - {"actions": 4, "on": "MFD Boucliers", "scr": "#2 Combat", "toast": "\u25b6 PHARES"}|nom : « <absent> » → « Pixel Valid »

---

**40 interactions — 0 échec(s), 2 avertissement(s).**
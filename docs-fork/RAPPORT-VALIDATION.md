# Rapport de validation — StarCommand Fork

Généré le 2026-12-08 09:27. 40 interactions validées (captures avant/après).

| Surface | Contrôle | Action | Attendu | Résultat |
|---|---|---|---|---|
| page principale | ⏻ | clic | effet observable ou dialog | OK |
| page principale | btnIcon | clic | effet observable ou dialog | OK |
| page principale | Tester | clic | effet observable ou dialog | OK |
| page principale | Appliquer | clic | effet observable ou dialog | OK |
| page principale | ✕ | clic | effet observable ou dialog | OK |
| page principale | Éditeur layout | clic | effet observable ou dialog | OK |
| page principale | Éditeur panneaux | clic | effet observable ou dialog | OK |
| page principale | Éditeur éléments | clic | effet observable ou dialog | OK |
| page principale | combo MFD Vaisseau | item suivant | l'état change | OK |
| designer layout | Supprimer | clic | effet observable ou dialog | OK |
| designer layout | Dupliquer | clic | effet observable ou dialog | OK |
| designer layout | Enregistrer | clic | effet observable ou dialog | OK |
| designer layout | Enregistrer sous | clic | effet observable ou dialog | OK |
| designer layout |  | clic | effet observable ou dialog | WARN |
| designer layout | + Ajouter un écran | clic | effet observable ou dialog | OK |
| designer layout | + Rectangle | clic | effet observable ou dialog | OK |
| designer layout | − | clic | effet observable ou dialog | OK |
| designer layout | Recadrer | clic | effet observable ou dialog | OK |
| designer layout | Mode : placé | clic | effet observable ou dialog | OK |
| designer layout | + écran | appel direct | un écran / rectangle ajouté | OK |
| designer layout | + rectangle | appel direct | un écran / rectangle ajouté | OK |
| designer layout | dupliquer rectangle ×2 | deux clics | deux rectangles ajoutés | OK |
| designer layout | n° écran 77 (inexistant) | saisie | écran 77 créé, rectangle conservé | OK |
| designer panneaux | Supprimer | clic | effet observable ou dialog | OK |
| designer panneaux | Dupliquer | clic | effet observable ou dialog | OK |
| designer panneaux | Enregistrer | clic | effet observable ou dialog | OK |
| designer panneaux | Enregistrer sous | clic | effet observable ou dialog | OK |
| designer panneaux |  | clic | effet observable ou dialog | WARN |
| designer panneaux | + Ajouter un élément | clic | effet observable ou dialog | OK |
| designer panneaux | détail : fonction par instance | saisie | fonction de l'instance changée | OK |
| designer éléments | combo Afficheur altitude | item suivant | l'élément change | OK |
| designer éléments | combo indicator | item suivant | l'élément change | OK |
| designer éléments | combo vehicle.physics.heading | item suivant | l'élément change | OK |
| page web | bouton BOOST | clic | toast + action journalisée | OK |
| page web | bouton BOOST OFF | clic | toast + action journalisée | OK |
| page web | bouton TRAINES | clic | toast + action journalisée | OK |
| page web | bouton PHARES | clic | toast + action journalisée | OK |
| page web | flèche de bande | clic | panneau courant changé | OK |
| page web | swipe | glissement | écran changé | OK |
| page web | champ nom appareil | saisie | nom persisté en localStorage | OK |

## Captures avant / après

- **page principale › ⏻** (clic) — OK
  - avant : `docs-fork/screenshots/validation/001_main___before.png`
  - après : `docs-fork/screenshots/validation/002_main___after.png`
- **page principale › btnIcon** (clic) — OK
  - avant : `docs-fork/screenshots/validation/003_main_btnIcon_before.png`
  - après : `docs-fork/screenshots/validation/004_main_btnIcon_after.png`
- **page principale › Tester** (clic) — OK
  - avant : `docs-fork/screenshots/validation/005_main_Tester_before.png`
  - après : `docs-fork/screenshots/validation/006_main_Tester_after.png`
- **page principale › Appliquer** (clic) — OK
  - avant : `docs-fork/screenshots/validation/007_main_Appliquer_before.png`
  - après : `docs-fork/screenshots/validation/008_main_Appliquer_after.png`
- **page principale › ✕** (clic) — OK
  - avant : `docs-fork/screenshots/validation/009_main___before.png`
  - après : `docs-fork/screenshots/validation/010_main___after.png`
- **page principale › Éditeur layout** (clic) — OK
  - avant : `docs-fork/screenshots/validation/011_main_Éditeur_layout_before.png`
  - après : `docs-fork/screenshots/validation/012_main_Éditeur_layout_after.png`
- **page principale › Éditeur panneaux** (clic) — OK
  - avant : `docs-fork/screenshots/validation/013_main_Éditeur_panneaux_before.png`
  - après : `docs-fork/screenshots/validation/014_main_Éditeur_panneaux_after.png`
- **page principale › Éditeur éléments** (clic) — OK
  - avant : `docs-fork/screenshots/validation/015_main_Éditeur_éléments_before.png`
  - après : `docs-fork/screenshots/validation/016_main_Éditeur_éléments_after.png`
- **page principale › combo MFD Vaisseau** (item suivant) — OK
  - avant : `docs-fork/screenshots/validation/017_main_combo_MFD_Vaisseau_before.png`
  - après : `docs-fork/screenshots/validation/018_main_combo_MFD_Vaisseau_after.png`
- **designer layout › Supprimer** (clic) — OK
  - avant : `docs-fork/screenshots/validation/019_layout_Supprimer_before.png`
  - après : `docs-fork/screenshots/validation/020_layout_Supprimer_after.png`
- **designer layout › Dupliquer** (clic) — OK
  - avant : `docs-fork/screenshots/validation/021_layout_Dupliquer_before.png`
  - après : `docs-fork/screenshots/validation/022_layout_Dupliquer_after.png`
- **designer layout › Enregistrer** (clic) — OK
  - avant : `docs-fork/screenshots/validation/023_layout_Enregistrer_before.png`
  - après : `docs-fork/screenshots/validation/024_layout_Enregistrer_after.png`
- **designer layout › Enregistrer sous** (clic) — OK
  - avant : `docs-fork/screenshots/validation/025_layout_Enregistrer_sous_before.png`
  - après : `docs-fork/screenshots/validation/026_layout_Enregistrer_sous_after.png`
- **designer layout › ** (clic) — WARN
  - avant : `docs-fork/screenshots/validation/027_layout__before.png`
  - après : `docs-fork/screenshots/validation/028_layout__after.png`
- **designer layout › + Ajouter un écran** (clic) — OK
  - avant : `docs-fork/screenshots/validation/029_layout___Ajouter_un_écran_before.png`
  - après : `docs-fork/screenshots/validation/030_layout___Ajouter_un_écran_after.png`
- **designer layout › + Rectangle** (clic) — OK
  - avant : `docs-fork/screenshots/validation/031_layout___Rectangle_before.png`
  - après : `docs-fork/screenshots/validation/032_layout___Rectangle_after.png`
- **designer layout › −** (clic) — OK
  - avant : `docs-fork/screenshots/validation/033_layout___before.png`
  - après : `docs-fork/screenshots/validation/034_layout___after.png`
- **designer layout › Recadrer** (clic) — OK
  - avant : `docs-fork/screenshots/validation/035_layout_Recadrer_before.png`
  - après : `docs-fork/screenshots/validation/036_layout_Recadrer_after.png`
- **designer layout › Mode : placé** (clic) — OK
  - avant : `docs-fork/screenshots/validation/037_layout_Mode___placé_before.png`
  - après : `docs-fork/screenshots/validation/038_layout_Mode___placé_after.png`
- **designer layout › + écran** (appel direct) — OK
  - avant : `docs-fork/screenshots/validation/039_layout___écran_before.png`
  - après : `docs-fork/screenshots/validation/040_layout___écran_after.png`
- **designer layout › + rectangle** (appel direct) — OK
  - avant : `docs-fork/screenshots/validation/041_layout___rectangle_before.png`
  - après : `docs-fork/screenshots/validation/042_layout___rectangle_after.png`
- **designer layout › dupliquer rectangle ×2** (deux clics) — OK
  - avant : `docs-fork/screenshots/validation/043_layout_dup_before.png`
  - après : `docs-fork/screenshots/validation/044_layout_dup_after.png`
- **designer layout › n° écran 77 (inexistant)** (saisie) — OK
  - avant : `docs-fork/screenshots/validation/045_layout_num_before.png`
  - après : `docs-fork/screenshots/validation/046_layout_num_after.png`
- **designer panneaux › Supprimer** (clic) — OK
  - avant : `docs-fork/screenshots/validation/047_panel_Supprimer_before.png`
  - après : `docs-fork/screenshots/validation/048_panel_Supprimer_after.png`
- **designer panneaux › Dupliquer** (clic) — OK
  - avant : `docs-fork/screenshots/validation/049_panel_Dupliquer_before.png`
  - après : `docs-fork/screenshots/validation/050_panel_Dupliquer_after.png`
- **designer panneaux › Enregistrer** (clic) — OK
  - avant : `docs-fork/screenshots/validation/051_panel_Enregistrer_before.png`
  - après : `docs-fork/screenshots/validation/052_panel_Enregistrer_after.png`
- **designer panneaux › Enregistrer sous** (clic) — OK
  - avant : `docs-fork/screenshots/validation/053_panel_Enregistrer_sous_before.png`
  - après : `docs-fork/screenshots/validation/054_panel_Enregistrer_sous_after.png`
- **designer panneaux › ** (clic) — WARN
  - avant : `docs-fork/screenshots/validation/055_panel__before.png`
  - après : `docs-fork/screenshots/validation/056_panel__after.png`
- **designer panneaux › + Ajouter un élément** (clic) — OK
  - avant : `docs-fork/screenshots/validation/057_panel___Ajouter_un_élément_before.png`
  - après : `docs-fork/screenshots/validation/058_panel___Ajouter_un_élément_after.png`
- **designer panneaux › détail : fonction par instance** (saisie) — OK
  - avant : `docs-fork/screenshots/validation/059_panel_detail_before.png`
  - après : `docs-fork/screenshots/validation/060_panel_detail_after.png`
- **designer éléments › combo Afficheur altitude** (item suivant) — OK
  - avant : `docs-fork/screenshots/validation/061_elem_combo_Afficheur_altitude_before.png`
  - après : `docs-fork/screenshots/validation/062_elem_combo_Afficheur_altitude_after.png`
- **designer éléments › combo indicator** (item suivant) — OK
  - avant : `docs-fork/screenshots/validation/063_elem_combo_indicator_before.png`
  - après : `docs-fork/screenshots/validation/064_elem_combo_indicator_after.png`
- **designer éléments › combo vehicle.physics.heading** (item suivant) — OK
  - avant : `docs-fork/screenshots/validation/065_elem_combo_vehicle.physics.heading_before.png`
  - après : `docs-fork/screenshots/validation/066_elem_combo_vehicle.physics.heading_after.png`
- **page web › bouton BOOST** (clic) — OK
  - avant : `docs-fork/screenshots/validation/034_web_btn_0_before.png`
  - après : `docs-fork/screenshots/validation/034_web_btn_0_after.png`
- **page web › bouton BOOST OFF** (clic) — OK
  - avant : `docs-fork/screenshots/validation/035_web_btn_1_before.png`
  - après : `docs-fork/screenshots/validation/035_web_btn_1_after.png`
- **page web › bouton TRAINES** (clic) — OK
  - avant : `docs-fork/screenshots/validation/036_web_btn_2_before.png`
  - après : `docs-fork/screenshots/validation/036_web_btn_2_after.png`
- **page web › bouton PHARES** (clic) — OK
  - avant : `docs-fork/screenshots/validation/037_web_btn_3_before.png`
  - après : `docs-fork/screenshots/validation/037_web_btn_3_after.png`
- **page web › flèche de bande** (clic) — OK
  - avant : `docs-fork/screenshots/validation/038_web_band_before.png`
  - après : `docs-fork/screenshots/validation/038_web_band_after.png`
- **page web › swipe** (glissement) — OK
  - avant : `docs-fork/screenshots/validation/039_web_swipe_before.png`
  - après : `docs-fork/screenshots/validation/039_web_swipe_after.png`
- **page web › champ nom appareil** (saisie) — OK
  - avant : `docs-fork/screenshots/validation/040_web_nom_before.png`
  - après : `docs-fork/screenshots/validation/040_web_nom_after.png`
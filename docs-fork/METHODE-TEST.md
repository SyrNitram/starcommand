# Méthode de test et de validation — opérationnalisée

Version opérationnelle de la méthode dictée par l'utilisateur (8 déc. 2026),
consignée dans la doc officielle :
`_Docs/01_Projets/003_StarCommand/7- Méthode de test et de validation.md`.
Ce document en donne les artefacts et les commandes du fork.

## Les quatre étapes → artefacts du fork

1. **Liste toutes les pages et leur contenu attendu.**
   → `docs-fork/SPEC-PAGES.md` : pages P1…P9 avec contenu attendu, justification
   (spec ou code) et contrôle de couverture de la spec (trous listés).

2. **Pour chaque contenu associable à une action, liste toutes ses actions.**
   → à produire par page dans `docs-fork/SPEC-PAGES.md` (section actions), dérivé
   des contenus de l'étape 1.

3. **Pour chaque action, chaque possibilité + résultat attendu visuel et
   fonctionnel.**
   → dictionnaire `EXPECT` de `tests/validate_ui.py` (un résultat attendu
   concret par contrôle : geste déclencheur, résultat visuel, résultat
   fonctionnel, ce qui ne doit pas bouger) + colonne « Résultat attendu » des
   rapports.

4. **Observer front et back avant/après, commenter, comparer, conclure.**
   → `tests/validate_ui.py` : pour chaque interaction, capture avant/après
   (front : grab Qt / Playwright ; back : signature d'état + `/api/actions`),
   description des deux images, comparaison, actions non désirées non réalisées,
   verdict OK/WARN/FAIL = comparaison attendu ↔ observation.
   **4b/4c** : la boucle parcourt tous les contrôles d'une surface puis passe à
   la surface suivante ; chaque contrôle décline tous ses cas (valeur, item,
   confirmation) avant de passer au contrôle suivant.

## Commandes

```
.venv/Scripts/python tests/test_app.py          # checks fonctionnels de base
.venv/Scripts/python tests/validate_ui.py       # validation instrumentée + rapports
.venv/Scripts/python tests/audit_fonctions.py   # audit des fonctions (exe réel)
.venv/Scripts/python tests/shoot_web.py         # captures de la page web
```

`validate_ui.py` écrit `docs-fork/RAPPORT-VALIDATION.md` et `.html` (HTML
autonome, images base64) avec, par interaction : action menée, résultat attendu,
observation image avant, observation image après, comparaison des deux images,
actions non désirées non réalisées, résultat = comparaison attendu ↔ observation.

## Règles

- Aucune étape sautée : 2 dérivé de 1, 3 dérivé de 2, 4 dérivé de 3.
- Harness sur le vrai Controller (pas de double) pour que l'observation soit
  celle de l'app réelle.
- Données de test sauvegardées et restaurées autour du run.
- Avertissements honnêtes (effets hors capture documentés, jamais masqués).
- Lots de corrections consignés dans `docs-fork/JOURNAL.md` ; bugs utilisateur
  dans `6- Bug constaté.md` (spec du vault, section v1.0.0).
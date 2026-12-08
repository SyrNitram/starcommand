# Bugs utilisateur — retour du 08/12/2026 07h15

Transcrit **tel quel** depuis le README du fork (où l'utilisateur l'avait écrit),
déplacé ici pour garder le README lisible. La spec du vault
(`_Docs/01_Projets/003_StarCommand/`) n'est **pas** modifiée par ce fork : ce
fichier est le registre de bugs côté fork (le fork est traité comme la branche
principale du projet).

---

## Texte brut de l'utilisateur

> J'aime beuaocup le style, les couleur, le coté sobre et discret, legerment bleu nuit. Tres Tres Bien. néanmoins l'interface
> faittres pauvre. texte minicule dans des case imens petit chiffre, bref c'est pas la folie. crer des element avec des chose
> parametre dedans, pas que des bouton rectangle . des acri interessant avec des rond placé a des endroit, les encert d'affichage de
> valeur des jauge plus representatif et aprametre pour les acomagner d'un valeur (val/max ou % par exemple. bref ce qui existe de
> meiux comme interfaces et desgin d'ui. tout en gardant ce style si possible. aussi chaque cran doit maximiser l'espace de panel
> donc pas de bandeau starcommande, ni de beandau layout.
>
> autres bug , le chnagement de layout ne fait pas chnager les ecran, le
> chgnagment du numero d'ecran de cghange pas l'ecran . bref ca ne marche pas
>
> les croix de supresion dans les parametre sont marsqué a droite par le bord de page.
> Pas de champs pour changer le nom d'ecran conneté ou enregistré, pas de selection de numero par defut dans la liste des ecran enregistré. mise a jour des liset d'ecran et de leur dimension trop lentes (redimensionnement ecran pc). pas de reconnasiance de plusiquers fenetre differente pc. PAs d'indication si un ecran est deja enregistré.
>
> Page par defaut trop petit pour afficher toute l'ui en largeur. element masquée partiellement.
> liste des panel associé a chaque numero d'ecran illisible passé 3 panel par ecran. il faut faire plusiquere lignes qaund ca depase.
>
> layout edito, la taille en pouce est pas a l'echel, l'ecran 5" fait presque la moitié de la largeur d'un ecran 28" en largeur. c'est faux.
> La maise a l'echelle des elements ne suit pas la page en passage en plein ecran la liste deviens rempli de vide entre des element minuscules.
> Les bouton +ecrna et +rectanlge ne fonctionne pas. le bouton dupliquer rectangle ne marche qu'une fois. mettre un numero qui n'existe pas dnas la liste supprime le rectangle.
> la preview des ecran n'affiche pas le preveiw reell a l'echel du retangle. quand on dezoom les texte grossise pour maintnenir leur taille de police. ce n'est pas l'attendu.

## Découpage en bugs actionnables

### UI / design (garder le style bleu nuit sobre)
- U-1 Interface pauvre : texte minuscule dans des cases immenses, petits chiffres.
- U-2 Créer des éléments paramétrés, pas que des boutons rectangles : arcs avec
  ronds placés à des endroits, encarts d'affichage de valeur, jauges plus
  représentatives, paramètres d'accompagnement (val/max ou %).
- U-3 Chaque écran maximise l'espace de panel : pas de bandeau StarCommand, pas
  de bandeau layout (web).

### Bugs fonctionnels
- B-1 Le changement de layout ne fait pas changer les écrans.
- B-2 Le changement du numéro d'écran ne change pas l'écran.
- B-3 Croix de suppression dans les paramètres coupées par le bord de page.
- B-4 Pas de champ pour changer le nom d'un écran connecté ou enregistré.
- B-5 Pas de sélection de numéro par défaut dans la liste des écrans enregistrés.
- B-6 Mise à jour des listes d'écrans et de leurs dimensions trop lente
  (redimensionnement écran PC).
- B-7 Pas de reconnaissance de plusieurs fenêtres différentes PC.
- B-8 Pas d'indication si un écran est déjà enregistré.
- B-9 Page par défaut trop petite pour afficher toute l'UI en largeur ; éléments
  masqués partiellement.
- B-10 Liste des panneaux par numéro d'écran illisible au-delà de 3 panneaux :
  il faut plusieurs lignes quand ça dépasse.
- B-11 Layout editor : taille en pouces pas à l'échelle (5" ≈ moitié de la
  largeur d'un 28").
- B-12 Layout editor : la mise à l'échelle des éléments ne suit pas la page en
  plein écran (liste remplie de vide entre éléments minuscules).
- B-13 Layout editor : les boutons « + écran » et « + rectangle » ne fonctionnent
  pas.
- B-14 Layout editor : le bouton dupliquer rectangle ne marche qu'une fois.
- B-15 Layout editor : mettre un numéro qui n'existe pas dans la liste supprime
  le rectangle.
- B-16 Layout editor : la preview des écrans n'affiche pas le preview réel à
  l'échelle du rectangle.
- B-17 Layout editor : au dézoom, les textes grossissent pour maintenir leur
  taille de police — pas l'attendu (ils doivent shrink avec le rectangle).

## Statut de traitement

- B-1 : corrigé (re-render de la carte LAYOUT au changement de layout).
- B-2 : corrigé (n° d'écran → écran affiché par l'appareil, poll web).
- U-3 : en cours (retrait des bandeaux web).
- U-1/U-2 : en cours (éléments paramétrés : jauges radiales, encarts valeur
  val/max/%, ronds).
- B-3…B-17 : à faire.
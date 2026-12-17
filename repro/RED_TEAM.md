# Consigne pour une reproduction indépendante et une red team

À donner tel quel à un autre agent (autre modèle de préférence) ou à une personne. Vous n'avez rien écrit dans ce dépôt :
votre rôle est de **casser** nos affirmations, pas de les confirmer.

## Règles

- Partir d'un **clone neuf** sur un disque où il y a de la place (environ 10 Go), pas du dossier de travail du projet.
  Vérifier le commit : `git checkout $(git log -1 --format=%H -- SHA256SUMS)`.
- Ne rien pousser, ne rien modifier dans le dépôt d'origine. Écrire dans votre propre dossier.
- Machine du projet : une seule compilation Lean à la fois (environ 10 Go de mémoire chacune), priorité basse
  (`nice -n 19`), pas sur les cœurs déjà occupés.
- Chaque affirmation de votre rapport cite une commande et sa sortie. Pas de « semble correct » sans commande.

## 1. Reproduire (suivre `REPRODUCE.md`)

Niveaux 0, 1, 2, puis 3 si le temps le permet. Noter pour chacun : commit, durée, sortie finale, écarts.

## 2. Attaquer

Pour chaque point : ce que vous avez essayé, ce qui s'est passé, et si c'est un défaut.

1. **Les énoncés disent-ils ce que le README annonce ?** Le noyau vérifie les preuves, pas le sens. Lire la définition
   de `leechCoeff` (`lean/FrustratedOptimality/LeechCoeff.lean`) et les théorèmes cités dans le tableau du `README.md` :
   hypothèses trop fortes, énoncé vide, quantificateur mal placé, constante différente de celle du texte ?
2. **Les contrôles peuvent-ils être trompés ?** `repro/check_axioms.py`, `repro/numeric.py`, `repro/lean.sh` : trouver
   une modification fausse du dépôt qui passe quand même (exemples à essayer : un `sorry` dans un module, un théorème
   renommé, un `axiom` ajouté, un certificat JSON modifié, un disque de `LeechZeros51.lean` agrandi).
3. **Les nombres.** Recalculer avec votre propre code (pas nos scripts) au moins : a(2) = 196560, a(3) = 16773120 ; un zéro
   dans le disque de centre 12,38401… + 23,32995… i ; l'absence de zéro pour Re s ≥ 13,412.
4. **Les références.** Vérifier sur la source (pas de mémoire) que Nakamura–Pańkowski 2016, cor. 1.6, et Proskurin 2012
   disent ce que le README leur attribue.
5. **Les empreintes.** Que garantit réellement `SHA256SUMS` ? Que ne garantit-il pas ?
6. **Ce qui n'est pas dit.** Une affirmation du README ou de `REPRODUCE.md` que rien dans le dépôt ne soutient.

Points faibles déjà connus (inutile de les signaler à nouveau, sauf pour les aggraver) : Mathlib et TauCeti sont
téléchargées compilées et ne sont pas relues ; `leanchecker` utilise le même noyau que `lean` ; M5 n'est pas couvert par
`repro/lean.sh` ; `SHA256SUMS` est dans le même dépôt que les fichiers ; la liste des 51 zéros n'est pas déclarée
complète ; `LadderE1.lean` et `D5D6Uniqueness.lean` contiennent des `sorry` hors du tableau.

## 3. Rapport

Un fichier `RED_TEAM_REPORT.md` dans votre dossier, avec : modèle ou nom, date, commit, machine ; résultat de chaque
niveau ; chaque attaque avec verdict **défaut**, **faiblesse** ou **rien trouvé** ; et pour chaque défaut, la commande
qui le montre. Un rapport sans défaut est un résultat valable.

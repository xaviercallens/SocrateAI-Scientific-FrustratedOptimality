# Pince — plan de travail en autonomie (28 déc. 2026)

Ordre de Xav du 28 déc. : « fait un plan et implement en autonomie avec workflow, loop et goal et vérification sur agy via ASH et AMCP ».
Lecture retenue : enchaîner les lots sans attendre un ordre entre chacun. Restent en vigueur : un lot = une branche = une PR ;
étage X et étage B séparés ; aucun palier posé ; aucun merge par l'agent ; rien dans `paper/` ; V2 par agy (autre famille) pour
chaque lot, publiée sur AMCP. L'import du cycle EPR et la proposition P3 attendent l'accord de Xav.

## Boucle (une itération par lot)
1. Lire l'état : PR ouvertes, rapports V2, `RESULTS_LOG.md`.
2. Exécuter le lot jusqu'à sa porte (critère d'arrêt ci-dessous).
3. Commit, PR, V2 agy en worktree isolé (`agora/agy/v2-pince-<lot>`), publication AMCP (`claude-code-xavkal-svr2`, kind `result`).
4. Lire le rapport V2, le committer tel quel (chemins machine masqués), corriger dans des commits séparés.
5. Si une porte échoue ou qu'un bras faux gagne : l'écrire, s'arrêter sur ce lot, passer au suivant s'il n'en dépend pas.

## Objectifs et critères de sortie
| id | objectif | sortie (preuve) | arrêt |
|---|---|---|---|
| G-PC | lot PC | PR 63, V2 agy accept_with_notes, corrections poussées | fait |
| G-PA | lot PA | PR 64, rapport V2 agy commité, corrections | rapport `reject` sur la §2 de `PA.md` : retirer la preuve, garder le lemme |
| G-PB0 | porte de littérature de PB | `PB/literature.md` avec l'énoncé exact lu à la source | l'énoncé ne donne pas « zéro de F_θ ⇒ zéros de Z proches » |
| G-PB1 | dry run des quatre contrôles | sortie archivée, chaque contrôle passé ou dit non exécutable avec la raison | un contrôle échoue |
| G-PB2 | NaCl, CsCl, ZnS | étage X (recherche), puis étage B (certificat) ; rapport PB1 à PB4 | coût de l'étage B au-delà de 72 h-cœur : arrêt et chiffrage (règle de F45) |
| G-P4 | énoncé Lean du pont « zéro tordu ⇒ zéros proches » | énoncé figé, compilé comme `Prop` sans preuve, soumis à Xav | aucune preuve avant sa relecture |
| G-P3, G-EPR | P3, import EPR | — | attendent Xav |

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

## État au 28 déc., après midi
- G-PC et G-PA : fusionnés par Xav (PR 63 et 65) ; la seconde V2 locale de PA est en PR 66.
- G-PB0 : passée. G-PB1 : contrôle négatif A₂ tenu à l'étage X ; les trois autres demandent l'étage B.
- G-PB2 : étage X fait (`RESULT_PB.md`), porte de coût passée sur le papier (`PB/EVALUATOR.md`) ; prochaine itération : étage B,
  d'abord CsCl avec le seul premier 11 (q = 11) comme essai de bout en bout de la chaîne, puis NaCl (q = 81 345).
- G-PB2, soir du 28 déc. : étage B fait pour CsCl (σ* ≥ 2,10) et NaCl (σ* ≥ 1,79), `RESULT_PB_B.md`, V2 accept_with_notes ;
  ZnS avec premiers impairs {7, 11, 19} : σ* ≥ 1,855 (`RESULT_PB_ZNS.md`, tag `prereg/PINCE-PB-ZNS`), V2 due (VR-24).
  Torsion par 2 faite ensuite : T = {2, 3, 17}, σ*(ZnS) ≥ 1,93 (`RESULT_PB_ZNS.md` §5–8), V2 due (VR-25). Les trois cristaux ont
  leur pince fermée : NaCl [1,79 ; 2,24], CsCl [2,10 ; 2,310], ZnS [1,93 ; 2,200]. PB2 (angles complexes) reste ouvert.
- G-PB2, 29 déc. : étage B de PB2 certifié sur T* = {3, 5, 11, 17, 29, 41} à σ₀ = 1,855 (`RESULT_PB2_B.md`) ; V2 agy (VR-28) accept_with_notes : NaCl passe à [1,855 ; 2,24] et PB2 est tranchée oui, sous Righetti Th. B ; palier B posé par Xav (LL-52).
- G-P4 : énoncé compilé, soumis à Xav.

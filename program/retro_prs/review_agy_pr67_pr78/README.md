# Relecture par agy de nos PR amont #67 et #78 (24 déc. 2026)

Rapport de la seconde famille de modèle (Gemini), sur la consigne `program/CONSIGNE_AGY_relecture_PR67_PR78_2026-12-24.md`.
Verdict pour les deux : **à corriger**. Les calculs et les compilations sont confirmés ; les défauts sont dans le texte, dans un
script d'assemblage, dans la couverture des témoins et dans un comparateur.

## Ce que le producteur (Claude) a revérifié, une commande par constat
| Constat d'agy | Contrôle | Résultat |
|---|---|---|
| #67 : « two declarations … depend on no axiom » est faux | compte de `does not depend on any axioms` dans `compile_output.txt` | 1 |
| #67 : `W409.lean` imprime 14 lignes d'axiomes, pas 4 | `assemble.sh` garde les `#print axioms` amont : 7 + 3 lignes, plus les 4 des témoins | 14 |
| #67 : `cube_root_lower_rational` sans témoin | recherche du nom dans `Witnesses409.lean` | absent |
| #78 : comparateur dit « type-strict » mais ne l'est pas | la regex `(\w+): (\d+)` appliquée à `23244.5` et `23244n` | rend `23244` dans les deux cas |
| #78 : `k-phi+z*N/p` dit « non instrumenté » mais instrumenté | lecture de `number_probe.py` | instrumenté |
| #78 : titre « two they cannot » contre trois survivantes | lecture du README | confirmé |

Non revérifié par le producteur : les quatre mutants Lean d'agy, ses témoins supplémentaires (`VerifierWitnesses.lean`), ses comptes
sur les 49 sites `Number` (369 370 divisions non entières, maxima).

## Fichiers
Rapport, scripts et journaux d'agy, inchangés sauf les chemins de machine (remplacés par `OUT`, `CHECKOUT67`, `CHECKOUT78`,
`HOME`, `DATA_DISK`, `USER`). Non versionnés : son journal interne, et son dossier de travail Lean, qui contient des copies des
fichiers amont et de ses mutants (régénérable par `verify_pr67.py`). `VerifierWitnesses.lean` est gardé : c'est une unité de
compilation qui reprend les corps des fichiers CP-408/CP-409 du dépôt amont (leur auteur, licence CC BY 4.0), suivis des témoins d'agy.

## Suite
Rien n'a été poussé vers le dépôt amont, ni commenté. Les corrections sont à préparer par le producteur et à pousser sur décision
de Xav. Aucun palier promu.

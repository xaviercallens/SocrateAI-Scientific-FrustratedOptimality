# Addendum 1 à N1 (26 déc. 2026, après le premier passage, **non aveugle**)

Premier passage : **(i) échoue** (écart 2700612462901377024000 / 129477933340026851560636148613120000000).
Par la règle du PREREG : la table est mal transcrite, aucune conclusion. Résultat conservé dans
`RESULT_N1_run1_echec.json`.

Diagnostic (a posteriori) : l'écart est expliqué par **une seule** entrée, A₇²D₅², dont l'ordre vrai
serait le double de celui que j'avais écrit (|G₁|·|G₂| = 8 et non 4 ; de mémoire, G₂ y est d'ordre 4).
C'est la seule correction à une entrée et à facteur entier ≤ 50 qui rétablit (i).

Second passage, avec cette seule correction (`n1.py --a1`). Il n'a pas valeur de prédiction :
la correction a été choisie pour satisfaire (i). Seul (ii) reste un test, et il n'est pas indépendant
de (i) non plus si l'on sait que θ est une forme modulaire. **La table doit être confrontée à
Conway–Sloane, table 16.1, avant tout usage.**

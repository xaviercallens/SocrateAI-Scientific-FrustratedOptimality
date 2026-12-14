# CLAUDE.md — Claude Code

Lis d'abord `AGENTS.md` : toutes les règles y sont. Ce fichier ne fait qu'ajouter
les spécificités de Claude Code.

- Avant toute modification Lean : `cd lean && lake build` pour connaître l'état.
- Après chaque preuve close : `#print axioms <théorème>` et colle la sortie dans
  le message de commit.
- Ne lance pas `scan.py` en boucle : il dure ~9 min. Utilise `verify.py` (rapide)
  pour vérifier une modification de `leech_zeta.py`.
- python-flint : `x.gamma_upper(s)` calcule Γ(s, x) (x = self). L'ordre inverse a
  déjà produit un faux résultat (voir `LL.md`, LL-1).
- Commits petits, un échelon par commit, message `E<id>: <énoncé> — <tier>`.
- Quand tu es producteur d'une preuve, termine par une demande de vérification
  explicite (autre agent ou Xav). Ne marque jamais toi-même un tier A ou B.

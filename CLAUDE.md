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

## Point d'entrée pour une nouvelle session
- Chemin : `~/xdev/SocrateAI-Scientific-FrustratedOptimality` (lien vers
  `/home/xavkal/SocrateAI-Scientific-FrustratedOptimality`). Branche `main`, dépôt public.
- Lis dans l'ordre : `experiments/STRUCTURING_HYPOTHESIS.md` (conjectures C1-C8 et leurs statuts),
  puis le dernier dossier `experiments/F<n>_*` (PREREG, LOG, RESULT, VERIFY).
- Papier : `paper/frustrated_optimization_programme.tex` (EN) et `optimisation_frustree_programme_fr.tex`
  (FR), compilés avec `latexmk -xelatex`. N'y mets que des résultats acceptés par un vérificateur.
- Solveur Rust : `rust/frustopt` (`cargo test`). Arb : python-flint.
- Calculs : `taskset -c 2,3` ; runs > 30 min détachés avec checkpoint ; gros fichiers (`*.npy`, `*.bin`,
  `scratch/`) ignorés par git.
- Le DOI Zenodo n'est publié que sur décision explicite de Xav.

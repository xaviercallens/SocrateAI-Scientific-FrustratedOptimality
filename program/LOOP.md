# LOOP — une itération du flux de travail

```
 lire l'état        choisir        préenregistrer      exécuter        vérifier par       enregistrer        porte
 (git log, LL.md,   l'échelon      (tag prereg/<id>,   (budget fixé)   un 2e chemin       (LL.md, tableau,   humaine ?
  GOAL.md)          ouvert le      critère écrit                       (Rust / Arb /      commit             ----> oui : attendre
 ----------------> plus haut ----> AVANT de lancer) -------------->    Lean noyau) -----> E<id>: ... ------> non : itération
                                                                                           — proposed tier)   suivante
```

## Étapes

1. **Lire** : `git log -10`, `LL.md`, `program/GOAL.md`, notes de relecture éventuelles.
2. **Choisir** l'échelon ouvert le plus haut du tableau de `GOAL.md` qui ne dépend pas d'une porte humaine.
3. **Préenregistrer** : critère de réussite et budget écrits dans `program.md`, tag git `prereg/<id>`.
4. **Exécuter** dans le budget (30 min d'agent). Scripts reproductibles, aucun nombre sans source.
5. **Vérifier** par un chemin indépendant : Python contre Rust, Arb contre flottant, noyau Lean.
   Producteur ≠ vérificateur : l'agent qui produit ne promeut pas.
6. **Enregistrer** : `LL.md` (erreurs, leçons), tableau de `GOAL.md`, un commit par échelon
   `E<id>: <énoncé> — proposed tier X (awaiting review)`.
7. **Porte humaine ?** Si l'échelon suivant en franchit une, s'arrêter et poser la question.

## Où tourner

- Python/Arb : environnement avec `requirements.txt`. Rust : `rust/leech_scan` (cible sur `/mnt/data`).
- Lean : compiler avec `LEAN_PATH` sur le Mathlib existant (voir `lean/README.md`) ; `/` est presque plein.
- Index de recherche Lean : `tools/lean_index.py` (index sur `/mnt/data/xdev-cache/lean-index/`).

## Itérations faites

| # | Date | Échelon | Résultat |
|---|---|---|---|
| 1 | 2026-12-14 | F2 | borne certifiée Re s ≥ 13,412 ; accord avec la valeur numérique 13,4110697 |
| 4 | 2026-12-14 | F6x | Tore de Kronecker : le minimum de |H_N| s'effondre à 1e-15 jusqu'à σ = 12,9 puis reste > R_N dès 13,0 ; σ_K ∈ ]12,9 ; 13,0[ heuristique (Tier C) |
| 3 | 2026-12-14 | F3 | Lemme 1 de S–S appliqué à Leech : σ = 13,41107 (borne haute) ; rang 6 %–12 % dans la loi limite des réseaux aléatoires |
| 2 | 2026-12-14 | F5 | scan Rust (4 s) : 51 zéros pour Im s ≤ 1000, tous certifiés Arb (2 min) ; Re ρ de 12,0027 à 12,696 |

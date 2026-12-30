# CV1 — Certificats duaux : quand la version « vecteurs » donne la valeur « signes »

Ce dossier vérifie les points mathématiques de la note `program/CONVERGENCE_CERTIFICATS.md`. Il ne pose
aucun palier : tout ce qui suit est **proposé**, en attente d'un vérificateur.

## Contenu

| Fichier | Rôle |
|---|---|
| `check_certificats.py` | contrôle numérique (palier X), graine 20261229, code de sortie non nul si un contrôle échoue |
| `run_output.json` | sortie complète du run (environ 5 s sur un cœur) |
| `lean/SeriesCriterion.lean` | critère des résistances en série, dans les deux sens, pour toute longueur (Lean 4 v4.34.0-rc2, Mathlib) |
| `lean/mutants/` | trois énoncés faux, qui ne doivent pas compiler |

## Ce que vérifie le script

Le problème est de maximiser xᵀJx sur les signes. La relaxation est celle de Goemans–Williamson.
Le SDP dual (min Σy sous Diag(y) − J ⪰ 0) est résolu avec SCS 3.4.0, à une précision de 1e-10.

- **A. Cycles signés pondérés frustrés**, longueurs 3 à 8 : 359 instances, dont 99 exactes et 260 non
  exactes, plus 1 mise de côté (trop près de la frontière). Trois tests doivent toujours donner la même
  réponse : (SDP exact), (certificat Diag(x∘Jx) − J ⪰ 0 en un optimum x) et (1/w_min ≥ Σ des autres
  1/w). Résultat : **0 désaccord.**
- **B. Petits graphes**, n = 4 à 8, optimum discret exhaustif : 216 instances, dont 106 exactes et
  110 non exactes.
  - SDP exact ⟺ L_viol ⪯ L_sat : **0 désaccord**.
  - La borne nécessaire max w_e·R_sat(e) ≤ 1 tient sur toutes les instances exactes.
  - La borne suffisante Σ w_e·R_sat(e) ≤ 1 est vraie sur 82 instances, toutes exactes.
- **C. CHSH** comme 4-cycle signé à poids égaux : valeur discrète 2, valeur SDP 2,8284271246
  (2√2 = 2,8284271247). Le certificat a une valeur propre minimale de −0,618 : il échoue, comme le prévoit
  le critère (1 ≥ 3 est faux).
- **D. Témoins négatifs.**
  - Un critère faux (w_min ≤ Σ des autres w, les poids au lieu de leurs inverses) est en désaccord sur
    260 cas. *Témoin faible :* dès trois liaisons, ce critère est toujours vrai ; il répond donc
    « exact » partout et se trompe exactement sur les 260 cas inexacts. Il ne teste que la réponse
    constante (signalé par la relecture de seconde famille).
  - Un certificat muté (y multiplié par 0,9) échoue sur 99 cas où le vrai passe.

La loi des poids (modules log-uniformes dans [0,2 ; 5], signes au hasard, n ≤ 8) est choisie **hors** des
familles du pré-enregistrement WP5 (±J Erdős–Rényi, J gaussien). Les proportions affichées ne prédisent
donc rien pour H2 ou H3 de WP5. Aucune instance de ces familles n'a été tirée.

## Journal (écrit tel quel)

- **Run 1 : tolérance de 1e-5 sur l'écart SDP/discret, trop grossière.** Résultat : 2 désaccords
  apparents sur les cycles et 1 sur les graphes.
  - Diagnostic : près de la frontière, l'écart SDP est quadratique dans la marge du critère. Les
    écarts mesurés étaient de 5,6e-6 et 7,1e-6 pour des marges de −0,008 et −0,013.
  - Les instances exactes ont un écart d'au plus 1,3e-10.
  - Correction : la tolérance passe à 1e-8, et les écarts compris entre 1e-8 et 1e-6 sont mis de côté
    et comptés.
- **Run 2 : tout passe.** Code de sortie 0. Rejoué depuis l'emplacement final : sortie identique,
  octet pour octet.

Il n'y a pas de pré-enregistrement, parce que ce dossier vérifie des théorèmes connus ou démontrés ici.
Le résultat attendu (0 désaccord) est dicté par ces théorèmes, et ce n'est pas une recherche.

## Lean

Fichier `lean/SeriesCriterion.lean`, compilé avec `lake env lean` dans un projet Mathlib déjà construit
(même toolchain). Il n'est pas encore branché dans le `lakefile` de ce dépôt.

```
'Convergence.series_criterion' depends on axioms: [propext, Classical.choice, Quot.sound]
'Convergence.cycle_certificate_psd_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'Convergence.equal_weights_not_psd' depends on axioms: [propext, Classical.choice, Quot.sound]
```

- `series_criterion` : (∀ d, a(Σd)² ≤ Σ w d²) ⟺ a·Σ 1/w ≤ 1.
  - Sens direct : témoin d = 1/w.
  - Sens réciproque : lemme de Sedrakyan de Mathlib (`Finset.sq_sum_div_le_sum_sq_div`).
- `cycle_certificate_psd_iff` : la forme quadratique du certificat du cycle frustré (jauge où une seule
  liaison est violée) est positive ⟺ critère en série. C'est l'**équivalence**, dans les deux sens, pour toute longueur.
- `equal_weights_not_psd` : à poids égaux, le certificat échoue sur tout cycle frustré d'au moins trois
  liaisons.

Mutants (code de sortie 1 attendu, obtenu pour les trois) :
- M1 : Σw au lieu de Σ1/w (énoncé faux pour w = (½, ½), a = 1) ;
- M2 : `< 1` au lieu de `≤ 1` (faux au cas d'égalité) ;
- M3 : `1 ≤ n` au lieu de `2 ≤ n` (faux pour une seule liaison satisfaite, où c·(1/c) = 1).

## Littérature

Le critère du cycle n'est **pas nouveau**. Hong, Lee et Wei, *Optimal solutions and ranks in the max-cut
SDP*, arXiv:2109.02238 (2021), théorème 2, donnent la caractérisation complète des cycles pondérés, dans
les deux sens. Ce dossier le formalise ; il ne le revendique pas.

Le lemme du certificat (x dans le noyau de Diag(x∘Jx) − J) se trouve chez Bandeira, arXiv:1504.03987,
lemme 2.2. L'unicité du dual est chez Delorme–Poljak (1993) et de Carli Silva–Tunçel (2019).

## Relecture par une seconde famille (29 déc. 2026)

Deux relectures par Gemini (agy), sur le commit 4e3b700, rendent le même verdict : **accepté avec notes**.
Les deux ont tourné en même temps par erreur (deux lancements du même brief) ; chacune a sa graine, son
code et ses mutants. Leurs rapports et scripts sont dans `review_agy/run1` et `review_agy/run2`. Seule
modification : les chemins de la machine sont remplacés par `<OUT>`, `<checkout>`, `<cache>`,
`<lean-project>` et `$HOME`.

- **Confirmé :** rejeu octet pour octet ; recalcul indépendant (Clarabel en primal et Burer–Monteiro,
  autres graines, cycles 3 à 10, graphes jusqu'à n = 9, aucune famille WP5) sans désaccord ; Lean compilé
  avec les seuls axiomes standard ; six nouveaux mutants qui échouent, et leurs négations prouvées en Lean
  (fichiers recompilés ici : sortie 0, mêmes axiomes).
- **Corrigé dans la note et ce README :** la condition b ∈ im L du §4 ; l'attribution du §1 (le lemme 2.2
  de Bandeira est la version stricte, pour l'unicité) ; la littérature du §4 (Wei et al. 2018, Zelazo et
  Bürger 2014, Chen et al.) ; l'unicité inutile dans le corollaire ±J ; « creuses » pour une famille dense ;
  la portée du test nécessaire ; la description du témoin négatif ; « nécessité » au lieu d'« équivalence ».
- **Limite connue, non corrigée (un nouveau tour serait nécessaire) :** le contrôle des graphes n'a pas de
  marge sur la valeur propre du certificat, comme celle des cycles. Près de la frontière, l'écart du SDP est
  quadratique dans cette marge et peut passer sous TOL_VAL. Notre tirage n'a donné aucun désaccord, mais la
  relecture a trouvé un tel graphe dans le sien (valeur propre −1,3·10⁻⁶).
  Le tour `../CV1b_marge_valeur_propre/` refait ce contrôle avec la marge, sur un nouveau tirage :
  0 désaccord, toutes les prédictions tenues.


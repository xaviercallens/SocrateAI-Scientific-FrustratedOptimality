# RESULT_PA — lot PA de « Pince » (28 déc. 2026)

**Verdict.** `F8-A3` ne revendique pas l'unicité du zéro sur le tore (cas b, PA1 tenue à la lettre). Mais les cas d'égalité de ses
lemmes E et P2 la donnent en une demi-page, sans recouvrement du tore. Avec le lemme Lean `no_real_time`, on obtient une
**preuve proposée que σ*(Λ₂₄) n'est atteint par aucun zéro**. Elle n'est relue par personne d'autre que son producteur : V2 due.

- Lean : `no_real_time` et `not_attained` (conditionnel) compilent, axiomes standard, aucun `sorry` ; trois mutants réfutés dans le noyau.
- PA1 tenue à la lettre ; PA2 non testée (méthode `F42` non utilisée) ; PA3 manquée sur la longueur (43 lignes, prédiction < 40).
- Non fait : certification et formalisation de l'unicité (plan dans `PA.md` §4) ; PB.

Statut : C proposé (argument) ; Lean compilé, aucun palier posé. Détail : `PA.md`.
Reproduire : `VMEM_KB=40000000 ROOT=$PWD/lean bash lean/lc_leech.sh lean/Harmonic/BohrPoint.lean` ; idem pour `experiments/PINCE/PA/BohrPointMutants.lean`.

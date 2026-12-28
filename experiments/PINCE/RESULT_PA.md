# RESULT_PA — lot PA de « Pince » (28 déc. 2026)

**Verdict.** `F8-A3` ne revendique pas l'unicité du zéro sur le tore (cas b, PA1 tenue à la lettre). Mais les cas d'égalité de ses
lemmes E et P2 la donnent en une demi-page, sans recouvrement du tore. Avec le lemme Lean `no_real_time`, on obtient une
**preuve proposée que σ*(Λ₂₄) n'est atteint par aucun zéro**. V2 par agy (28 déc.) : **accept_with_notes**, aucune faille trouvée dans l'argument, quatre constats mineurs corrigés (`PA.md` §7).

- Lean : `no_real_time` et `not_attained` (conditionnel) compilent, axiomes standard, aucun `sorry` ; trois mutants réfutés dans le noyau.
- PA1 tenue à la lettre ; PA2 non testée (méthode `F42` non utilisée) ; PA3 manquée sur la longueur (43 lignes, prédiction < 40).
- Non fait : certification et formalisation de l'unicité (plan dans `PA.md` §4) ; PB.

Statut : C proposé (argument), V2 accept_with_notes ; Lean compilé, aucun palier posé (à poser par Xav). Détail : `PA.md`.
Reproduire : `VMEM_KB=40000000 ROOT=$PWD/lean bash lean/lc_leech.sh lean/Harmonic/BohrPoint.lean` ; idem pour `experiments/PINCE/PA/BohrPointMutants.lean`.

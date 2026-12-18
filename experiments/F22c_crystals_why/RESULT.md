# Pourquoi le sel chargé chante et pas la blende ? — résultat (18 déc. 2026, ~22 h 50)
Pré-enregistrement : PREREG.md (sha256 20429189…267fe), figé avant calcul. Producteur = Claude ; non vérifié ;
palier X (flottant, séries tronquées) ; aucun palier promu.

## Données (normes en quarts d'unité N' = 4|x|²)
- NaCl : (4, −6), (8, +12), (12, −8), (16, +6), (20, −24), (24, +24) … signe = parité de |x|².
- CsCl : (3, −8), (4, +6), (8, +12), (11, −24), (12, +8) … (premiers voisins de charge opposée, plus proches).
- ZnS  : (3, −4), (8, +12), (11, −12), (16, +6), (19, −12) …
Bornes de dominance recalculées : NaCl 2,2895 ; CsCl 2,3615 ; ZnS 2,1955 (identiques à ℤ³, BCC, diamant).

## Verdicts
- H1 (dominance) : **ne l'explique pas**, comme prédit — CsCl a la plus grande borne et ne chante pas (t < 25).
- H2 (équilibre des charges) : B(1,75) = NaCl 0,747 ; CsCl 0,800 ; ZnS 0,684 (B(2,0) : 0,614 ; 0,692 ; 0,526).
  **Réfutée** : CsCl est le plus équilibré, pas NaCl (ZnS est bien le moins équilibré).
- H3 (Bohr, tronqué à N' ≤ 4000) : minimum normalisé = 0 pour les TROIS à σ = 1,75 et 1,9 ; à 2,1 : NaCl 0,198,
  ZnS 0,048, CsCl 0. **Réfutée** : ZnS et CsCl peuvent aussi s'annuler sur le tore, au moins jusqu'à 1,9
  (heuristique : la queue tronquée, ~0,4–0,8, est du même ordre que la première couche).
- H4 (recherche prolongée) : **non concluante**. ZnS : aucune fenêtre terminée dans le budget (évaluateur mpmath
  trop lent au-delà de t = 10,5). CsCl : fenêtre [25,5 ; 30,5] indécise (saut de phase), arrêtée au budget.
- Exploration post hoc (non pré-enregistrée) : avec seulement les phases de 2 et 3 libres, CsCl et ZnS s'annulent
  déjà (minimum 0), NaCl non (0,42 ; il lui faut 2, 3, 5, 7, 11). Pas d'indicateur de hauteur tiré de cela.

## Lecture
Aucune des hypothèses testées ne sépare les trois cristaux. Le modèle de Bohr suggère au contraire que la blende et
CsCl ont eux aussi des zéros rebelles (Re s jusqu'à ~1,9–2,1), simplement pas encore trouvés : NaCl n'a lui-même
qu'UN zéro pour t < 35,5, à t ≈ 9,4 — probablement un zéro « précoce » plutôt qu'une différence de nature.
Prochaine étape (à pré-enregistrer) : évaluateur rapide (C ou Arb vectorisé) pour scanner ZnS et CsCl jusqu'à
t ≈ 200 ; prédiction issue de H3 : au moins un zéro avec Re s > 1,6 pour chacun.

## Addendum 23 h 30 — scan rapide en Rust (zetascan), t ≤ 200, 1,55 ≤ σ ≤ 2,30 (palier X)
Évaluateur : séries de Dirichlet des cristaux neutres (troncature N, erreur ~ |s| N^(1/2−σ)), grille 0,025 × 0,02,
minima locaux puis Newton. Contrôle positif : le zéro certifié du sel 1,75209738616 + 9,41645709877 i est retrouvé à
6·10⁻⁸ près. Résultat : **les trois cristaux chantent**. H4 (« la blende et CsCl chantent plus haut ») est confirmée.
- sel (NaCl) : 10 zéros rebelles sous t = 200, le premier à 1,7521 + 9,4165 i, le plus à droite Re ≈ 1,752 ;
- blende (ZnS) : 13 zéros, le premier à **1,7617 + 12,3044 i**, juste au-dessus de l'ancienne limite de recherche
  (10,5) ; le plus à droite Re ≈ 1,849 ;
- chlorure de césium (CsCl) : 7 zéros, le premier à **1,8549 + 45,3097 i** ; le plus à droite Re ≈ **2,0105**
  (t ≈ 108,94).
Observation (palier X, à expliquer) : des hauteurs presque communes aux trois cristaux (≈ 45,3 ; ≈ 89,7–90,7 ;
≈ 108,9 ; ≈ 172,3–172,4).
Conclusion : la question « pourquoi le sel chante et pas la blende » reposait sur une recherche trop basse. Le sel
chante simplement plus tôt. La vraie question devient : qu'est-ce qui fixe la hauteur du premier zéro et la partie
réelle maximale ?
À faire : certifier en Arb/Rouché au moins le premier zéro de la blende et celui de CsCl (évaluateur de Riemann
existant, précision à augmenter pour t ≈ 45).

## Round F22c-cert (2026-12-18, producer report: Claude Sonnet 5.5, not independently verified; tag `prereg/F22c-cert`)
Run `E1/e1_output.txt`, `E1/e1_results.json` (9.7 s, rc 0, single run, no addendum); dry run `E1/dry_output.txt`. All controls pass:
Madelung constants CsCl 1.76267477307099 ± 1.6e-15 and ZnS 1.63805505338879 ± 5.8e-16 (published 1.762675 and 1.638055), the theta
transformation against the definition (4e-89), direct lattice sums at s = 4 (1e-9 agreement).

**HZ1 holds.** Two zeros of charged crystals other than NaCl and diamond, certified by Rouché in Arb (300 bits), each alone in a disc
of radius 1e-8, entirely in Re s > 3/2:
| crystal | certified centre | |F′| | Rouché: left < right |
|---|---|---|---|
| zinc blende (ZnS) | 1.76173161316177 + 12.3044394673752 i | 0.780 | 3.4e-13 < 7.8e-9 |
| caesium chloride (CsCl) | 1.85488414074901 + 45.3097119638443 i | 1.029 | 1.8e-13 < 1.0e-8 |
Notes.
- The float centres of the handoff (1.7617316271 + 12.3044394712 i; 1.8548841229 + 45.3097119727 i) are 1.4e-8 and 1.8e-8 away from
  the zeros: they would not certify as such (disc 1e-8). The 3 Newton steps in Arb are part of the preregistered method.
- The negative control C5 (start 1.9 + 12.3 i) is weak: it ends near the ZnS zero but not converged (|F(c)| = 2e-5), and so fails
  the test; it shows that the test is not vacuous, not that 1.9 + 12.3 i is far from a zero.
- This certifies the existence of the zeros, which settles the question of the note: ZnS and CsCl do sing. It does not certify that
  they are the first zeros, nor the other zeros listed in the scans (float, tier X), nor Re s = 2.0105 for CsCl.
- Proposed tier: B for the two zeros after verification by someone other than the producer. Nothing is set here.
**Verification request.** Re-run `E1/f22c_e1.py` at `prereg/F22c-cert`; derive Θ for the two crystals independently (the sign pattern c(X) and the
three theta transformations); check the tail bound of PREREG_CERT §2 (the constants 10, 15/8, 40 and the range of t^4); recompute F at the
two centres with a different method (for example the Dirichlet series truncated, or mpmath with the same theta formulas).

## Round F22c-cert, corrected run (addendum 1, tag `prereg/F22c-cert-a1`; producer report, first-filter verification in `VERIFY_cert.md`)
The first-filter verifier (same model family) found that the tail bound was false for ZnS and the "z3" majorant was not Z³; the first run's
certificates are withdrawn as proofs. After addendum 1 (new tail 100 T³ e^(−3πT/16), true Z³, control C6, weaker negative control) the run at the
tag (`E1/e1_output2.txt`, `E1/e1_results2.json`) gives the same centres and **HZ1 holds again**: ZnS 1.76173161316177 + 12.3044394673752 i (2.6e-13 < 7.8e-9),
CsCl 1.85488414074901 + 45.3097119638443 i (2e-13 < 1.0e-8). Majorants now M = 105.6 and 44.4 (the verifier's values for Z³). All controls pass, C5 fails to certify as required.
`e1_output2_untagged_run.txt`: an earlier run of the same script made before the commit (my git error); it differs only in timings. Wording to keep: "Rouché certificate
after addendum, same-family first filter, cross-family check owed". No tier set; B proposed.

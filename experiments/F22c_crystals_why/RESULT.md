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

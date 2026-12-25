# NOTE BANKS1 — 23 décembre 2026
Lecture : W. Banks, arXiv:2612.09198 (exposé de la preuve Lean), caractères 0 à 300 000 sur 971 000 (sections 1 à 4.2), par extraits. Article de l'Atlas (arXiv:2612.08225) : résumé seulement.
Rejeu exact du modèle jouet de rang un (§2.3) sur y² = 4x³ − 4x, j ≤ 201, 51 coefficients non nuls, 0,1 s. Prédictions figées avant calcul (PREREG_BANKS1.md, sha256 ce55c60fdea21961…).
- P1 tenue : en p = 7, 11, 19, 23, 31 (inertes), v_p(a_j) ≥ −(j−1)/(p²−1) pour tous les j ; la borne est atteinte (marge minimale 0).
- P2 tenue : en p = 5, 13, 17 (décomposés), cette borne est violée 50, 48, 47 fois sur 51 ; la borne de hauteur un tient.
- P3 tenue, de peu : la part de log|α_j| portée par les premiers inertes ≥ 5 vaut 0,33 ; 0,35 ; 0,36 ; 0,37 ; 0,38 pour j = 41, 81, 121, 161, 201. Elle monte lentement ; « la moitié » est une limite, pas une valeur atteinte. Les premiers décomposés portent 0. Le reste est en 2 et 3, et dépend de la normalisation de la courbe (terme en O(j)).
Statut : palier B pour les nombres (exact, reproductible), L pour l'énoncé. Rien de nouveau : c'est le fait connu (groupe formel de hauteur deux aux premiers inertes, Katz) que l'exposé prend pour point de départ.
Ce que cela nous apprend : le pont fini–réel en rang un. La taille (place réelle) et la divisibilité (places finies) sont deux comptes du même nombre, reliés par la formule du produit ; seuls les premiers inertes « paient ».

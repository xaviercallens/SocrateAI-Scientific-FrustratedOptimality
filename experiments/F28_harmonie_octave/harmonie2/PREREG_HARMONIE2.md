# Harmonie 2 — d'autres matériaux, d'autres octaves ? (pré-enregistrement)
Figé le 19 déc. 2026 vers 0 h 40, avant tout calcul sur ces matériaux. Producteur : Claude. Vérificateur : à désigner.

Recherche préalable : McPhedran (Zeros of lattice sums 1–3, 2016), Bétermin (2021), Travěnec–Šamaj (2019) étudient les
zéros des sommes de réseau surtout dans la bande critique ; pas trouvé, dans une recherche rapide, d'étude des zéros à
droite de l'abscisse alignés sur 2πk/log p. Recherche non exhaustive : nouveauté NON revendiquée.

Règle proposée (palier C) : quand la charge d'un site est une fonction de sa norme modulo une puissance de p, les zéros
rebelles se placent près des hauteurs t = k·T_p, T_p = 2π/log p (« l'octave du premier p »). En 2D, pour le damier et
l'ordre √3×√3 triangulaire, la zêta se FACTORISE exactement :
  damier : Σ(−1)^(x+y)(x²+y²)^(−s) = −4(1 − 2^(1−s)) ζ(s) β(s) ;
  triangulaire √3×√3 (+2 si N ≡ 0 mod 3, −1 sinon) : −6(1 − 3^(1−s)) ζ(s) L(s, χ₋₃) ;
leurs zéros harmoniques sont alors EXACTEMENT sur Re s = 1 (pas rebelles). En 3D, pas de factorisation : la coupure
pousse ces zéros à droite (zéros rebelles alignés).

Matériaux (zetascan, Rust ; mêmes réglages : σ ∈ [1,55 ; 2,30] en 3D, [1,05 ; 2,0] en 2D ; t ≤ 150 ; grille 0,025 × 0,02) :
  perov : pérovskite ABO₃ (SrTiO₃) — coordonnées ×2, charge selon le nombre de coordonnées impaires : 0 → +2, 3 → +4,
          2 → −2, 1 → 0 (fonction de la norme mod 4).
  fluor : fluorine CaF₂ — coordonnées ×4, Ca (+2) en (2a,2b,2c), a+b+c pair ; F (−1) sur tous les points impairs
          (fonction de la norme mod 8).
  tri3d : cristal « 3-adique » hypothétique sur ℤ³ : +2 si N ≡ 0 mod 3, −1 sinon (neutre).
  stripe : ℤ³ avec charge (−1)^x (PAS une fonction de la norme) — témoin.
  check2, tri2 : témoins 2D à factorisation exacte.

Prédictions :
- H1 : perov et fluor ont des zéros rebelles (σ > 1,55) pour t ≤ 150, alignés sur T₂ (distance moyenne < 0,15), pas
  sur T₃ (> 0,20).
- H2 (décisive) : tri3d a des zéros rebelles alignés sur T₃ = 2π/log 3 = 5,719 (distance moyenne < 0,15) et PAS sur
  T₂ (> 0,20).
- H3 (témoin) : stripe n'est aligné ni sur T₂ ni sur T₃ (distance moyenne > 0,18 pour les deux).
- H4 (contrôle du code) : check2 et tri2 n'ont AUCUN zéro avec σ ≥ 1,05, t ≤ 150 (théorème : produits eulériens et
  facteur dont les zéros sont sur Re s = 1). Un zéro trouvé = bogue.
Minimum : 8 zéros par matériau pour conclure, sinon « non concluant ». Erreur de troncature heuristique annoncée.
Échec : H2 faux, ou H4 faux.

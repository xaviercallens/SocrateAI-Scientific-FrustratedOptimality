# Fibonacci 1 — zêta des distances de la chaîne de Fibonacci : pré-enregistrement
Figé le 18 déc. 2026 à 22 h 20, avant tout calcul. Producteur : Claude (session chat). Vérificateur : à désigner.

Recherche préalable (leçon LL-20) : le dépôt FO exclut les quasi-cristaux (F18 PREREG §, hors périmètre) ; l'article
cite Mantovanelli (arXiv:2609.04993) pour la « zêta de Fibonacci » Σ F_n^(−s), qui est un AUTRE objet (somme sur les
nombres de Fibonacci). La zêta des distances de la chaîne quasi-cristalline n'y figure pas. Revue de littérature
externe non faite : nouveauté NON revendiquée.

Objet. Chaîne x_n = n + ⌊n/τ⌋/τ (tuiles S = 1 et L = τ, fréquences 1/τ² et 1/τ, τ = nombre d'or).
Zêta des distances par point : Z(s) = 2 Σ_{d>0} f(d) d^(−s), avec, pour k ≥ 1, les deux distances
d = k + ⌊k/τ⌋/τ (poids 1 − {k/τ}) et d = k + (⌊k/τ⌋+1)/τ (poids {k/τ}). Densité ρ = 1/(1 + 1/τ²).
Témoin périodique : ℤ, Z = 2ζ(s), aucun zéro pour Re s > 1 (produit eulérien).
Approximants périodiques de période F_n : même formule avec 1/τ remplacé par F_(n−1)/F_n dans ⌊·⌋ et {·}
(longueurs de tuiles inchangées).
Queue rigoureuse : S(x) = Σ_{d≤x} f(d) = ρx + E(x), |E(x)| ≤ 3 (chaque k porte un poids total 1, ses distances sont à
moins de 1/τ de k(1 + 1/τ²)).

Prédictions :
- P1 (zéros rebelles) : Z a au moins un zéro avec Re s > 1 et 0 < t ≤ 200, certifié par Rouché en Arb (palier B).
- P2 (dominance) : le plus petit σ_dom au-delà duquel le premier terme domine tous les autres est entre 2 et 4.
- P3 (limite des cristaux) : pour les approximants n = 6, 8, 10, 12, le zéro le plus à droite trouvé dans la boîte
  1 < σ ≤ σ_dom, 0 < t ≤ 200 se rapproche de celui de la chaîne quand n croît (écart décroissant).
- Contrôle négatif : le même pipeline appliqué à ℤ (2ζ) ne trouve aucun zéro avec Re s > 1 dans la boîte.
Échec si : P1 sans zéro certifié dans la boîte ; P2 hors de [2, 4] ; contrôle négatif qui trouve un « zéro ».
P3 peut échouer sans invalider P1 (résultat consigné).

# L6 — recherche de littérature faite après le résultat (27 déc. 2026)

Rédigé avec l'assistance d'une IA (Claude). Aucun palier posé. Lu en entier : Lamzouri, *Zeros of the Epstein zeta function
to the right of the critical line* (arXiv 1907.06387v2, 13 pages). Lu en partie (introduction, énoncés, appendice) :
Lamzouri–Lester–Radziwiłł, *Discrepancy bounds for the distribution of the Riemann zeta-function and applications*
(arXiv 1402.6682v1). Les autres références ci-dessous sont citées **à travers ces deux textes**, sans avoir été lues.

## Ce qui est déjà connu

1. **La loi « nombre de zéros ≈ c·T dans une bande, avec c donné par un modèle de phases aléatoires » est un théorème,
   pas une idée nouvelle.** Pour les a-points de ζ dans ½ < σ₁ < σ < σ₂ < 1 : Borchsenius–Jessen (1948),
   N ∼ c(a, σ₁, σ₂)·T, avec c = (f′(σ₂) − f′(σ₁))/2π et f(σ) = E log|ζ(σ, X) − a| (X(p) indépendants uniformes sur le cercle).
   Pour les combinaisons linéaires de fonctions L (fonctions zêta d'Epstein) : Lee (2014) pour l'asymptotique,
   Gonek–Lee (2017), Lee (2017) et Lamzouri (2019) pour le terme d'erreur, Lamzouri–Lee (arXiv 2010.10490, non lu) pour
   les combinaisons générales près de la droite critique.
2. **Le modèle du théorème n'a pas de coupure** : c'est le produit eulérien aléatoire complet (P infini). La coupure
   « P ≈ hauteur » de L6 est donc une convention du producteur pour une hauteur finie, sans théorème derrière elle.
3. **La convergence vers le modèle est lente**, ce qui est cohérent avec nos comptes sous l'attendu à hauteur finie :
   discrépance ≪ (log T)^(−σ) (LLR, théorème 1.1) ; terme d'erreur du compte de zéros T/(log T)^(σ₁/(4J+2)+o(1))
   (Lamzouri, théorème 1.1, J fonctions L). LLR écrivent ne pas savoir prédire la vraie taille de la discrépance
   et donnent seulement une borne inférieure Ω(T^(1−2σ−ε)).
4. La formule de densité de L6 (Kac–Rice, poids |Λ′|²) et celle des théorèmes (dérivée seconde d'une fonction de Jensen)
   décrivent la même quantité par deux écritures ; leur égalité n'a pas été vérifiée ici.

## Ce qui n'est pas couvert mot pour mot par ces énoncés

- Notre combinaison K ζ(s)ζ(s − 11) + (24h − K) L(Δ, s) mélange un facteur dans sa bande critique (ζ(s − 11) pour
  11,5 < σ < 12) et des facteurs en convergence absolue (ζ(s), L(Δ, s)). Les théorèmes lus portent sur des fonctions L de
  même équation fonctionnelle dans ½ < σ < 1. La méthode (cadre de Bohr–Jessen) s'applique vraisemblablement ; ce n'est
  pas démontré ici et ce n'est pas revendiqué.
- La même littérature (Voronin 1976, Lee 2014 : N ≫ T zéros dans toute bande) rend probable que l'énoncé de L5
  (une infinité de zéros à droite du zéro réel pour chaque hauteur) soit un corollaire d'un résultat connu : à vérifier
  avant d'écrire « nouveau » pour L5.

## Conclusion sur la nouveauté de L6

- **Pas nouveau** : la loi elle-même, le modèle, la lenteur de la convergence.
- **Peut-être modestement nouveau, à confirmer** : les valeurs numériques des constantes pour la famille de Niemeier, et la
  mesure, à hauteur finie jusqu'à 10⁷, de l'écart entre comptes et modèle selon h (L6c). Cette mesure touche la question
  laissée ouverte par LLR (la vraie taille de la discrépance), mais par des comptes flottants non certifiés.
- Correction à faire dans tout texte futur : comparer d'abord aux constantes du modèle complet (P infini), qui ne sont pas
  encore calculées de façon convergée pour h = 10 (l'attendu y varie encore d'un facteur 5 entre P = 2·10³ et 10⁸).

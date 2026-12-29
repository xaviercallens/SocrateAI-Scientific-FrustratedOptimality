# P-C, étage 0 : σ*(NaCl) par la structure de Hecke — pré-enregistrement (29 déc. 2026, avant tout calcul sauf §2)

Producteur : Claude (machine XAVGAMSRV). Piste P-C de `experiments/LIT_REVIEW_2026-12/SIGMA_STAR_PRIOR_ART.md` §3, lancée sur
l'accord écrit de Xav (« Oui va y sur cette piste », 29 déc., 21 h 08). Tag `prereg/SIGMA-PC-0`. Aucun palier n'est posé ici.
Ce texte ne modifie pas la prédiction figée de P-C ; il la précise et la note (§5).

## 1. Existant (recherche faite avant gel)

- Pince actuelle : 1,855 ≤ σ*(NaCl) ≤ 2,24. La borne basse est le zéro certifié de PB2 (palier B, LL-52) ; la borne haute est
  le certificat de boîtes F33 (dominance F32 : 2,2900).
- Recherches flottantes déjà faites : PB2-X, angles complexes sur les 12 premiers premiers, σ_C ≈ 1,851 (N = 2·10⁵) ; F33 a
  observé des zéros jusqu'à Re ≈ 1,766.
- Littérature, 2 requêtes web ce jour. La factorisation ci-dessous, par discriminants et par ζ(2s)ζ(2s−1)/L(2s, χ), est
  **probablement classique** : Borwein–Choi, « On Dirichlet series for sums of squares » (formules produits pour r_N) ;
  Σ H(n) n^{−s} est la fonction zêta de Shintani (1972/1975) des formes binaires quadratiques définies positives
  (Datskovsky–Wright). Je n'ai lu ni l'un ni l'autre. Aucun résultat trouvé sur les zéros de ces séries à droite de 3/2.
  Rien n'est revendiqué comme nouveau pour l'identité ; seule l'application à σ* est visée.

## 2. Estimation grossière standard (faite avant gel, `pc_dominance_float.py`, palier X)

Seuil de dominance du premier terme, en flottant, N = 2·10⁵ : Z (NaCl) 2,2895, ce qui retrouve le 2,2900 certifié de F32 ;
G (série réduite, §3) **2,2736**. Le gain de la réduction sur ce critère est donc faible (0,016) : g(4) = 12 au lieu de b(4) = 6
coûte à la place 2 ce que les carrés impairs rapportent.

## 3. Objet et identité

Z_φ(s) = Σ b(n) χ_φ(n) n^{−s}, b(n) = (−1)ⁿ r₃(n), χ_φ complètement multiplicatif, χ_φ(p) = e^{iφ_p}. On pose
G_φ(s) = Z_φ(s) · (1 − χ(4)4^{−s}) · Π_{p impair} (1 − χ(p)²p^{−2s})(1 − p χ(p)²p^{−2s}), c'est-à-dire g = b ∗ c (`pc_coef.py`).
Pour σ > 3/2, le facteur est un produit eulérien absolument convergent et non nul, donc **Z_φ(s) = 0 ⟺ G_φ(s) = 0**.
Les zéros de NaCl à droite de 3/2, et σ*, sont ceux de G.

Dérivation (à partir de (H), prouvée dans `PINCE/PB/HECKE.md`, et de r₃(4n) = r₃(n)) : la chaîne p^{2j}n₀ a pour série
(1 − εX)/((1 − X)(1 − pX)), X = χ(p)²p^{−2s}, ε = (−n₀/p) ; la chaîne 4^a n′ a pour série (−1 + 2Y)/(1 − Y) si n′ est impair,
et 1/(1 − Y) si n′ ≡ 2 (mod 4), avec Y = χ(4)4^{−s}. D'où l'**identité S** : g(n) = 0 sauf si n = u·m·k², avec u ∈ {1, 2, 4},
m impair sans facteur carré, k impair sans facteur carré, premier à m ; et alors
- g(m k²) = −r₃(m) μ(k) J(−m, k),  g(4 m k²) = 2 r₃(m) μ(k) J(−m, k),  g(2 m k²) = r₃(2m) μ(k) J(−2m, k),

où J est le symbole de Jacobi. Donc G_φ(s) = Σ_m r₃(m)χ(m)m^{−s} · [−(1 − 2Y)]/L^{(2m)}_φ(2s, (−m/·)) + χ(2)2^{−s} Σ_m r₃(2m)χ(m)m^{−s}/L^{(2m)}_φ(2s, (−2m/·)) :
une somme infinie de produits eulériens, presque multi-affine en les e^{iφ_p}.

## 4. Prédictions figées (probabilités subjectives)

**P1 (identité S).** S tient exactement pour tout n ≤ 2·10⁵ (`pc_identity.py`). 85 %.
Bras faux, chacun doit échouer sur les données : (a) J(m, k) au lieu de J(−m, k) ; (b) facteur 1 au lieu de 2 pour u = 4 ;
(c) μ(k) omis. Un mutant qui « tient » rend le contrôle aveugle et doit être déclaré.

**P3 (σ_max(P), palier X).** σ_max(P) = le plus grand σ trouvé où G_N,φ(σ) = Σ_{n≤N} g(n)(1 − n/N)² χ_φ(n) n^{−σ} s'annule,
φ sur le tore des premiers ≤ P (2 compris), les autres χ(p) = 1. Méthode figée (`pc_search.py`) : 64 départs aléatoires (graine
20261229) ; zéro à σ = 1,80 par Gauss–Newton à norme minimale (comme PB2-X) ; puis SLSQP qui maximise σ sous Re G = Im G = 0 ;
zéro retenu si |G| < 10⁻¹⁰ Σ|g n^{−σ}| après polissage de Newton. P ∈ {41, 97, 199}, N ∈ {10⁵, 2·10⁵}.
- P3a (témoin positif) : σ_max(41) ≥ 1,853 (le zéro certifié de PB2 est sur ce tore ; 0,002 de marge de troncature). 90 %.
- P3b : σ_max(41) ∈ [1,855 ; 1,90]. 70 %.
- P3c : Δ = σ_max(199) − σ_max(41) ∈ [0,005 ; 0,06]. 55 %.
- P3d : σ_max(199) < 2,0. 90 %.
- **Bras concurrent H_sat** : σ* est fixé par les petits premiers ; il gagne si Δ < 0,002 pour les deux N.
- Fenêtre : un σ_max est une **minoration heuristique** de σ* ; ne pas trouver plus haut ne prouve rien.

## 5. Note de la prédiction d'origine de P-C

« Non en l'état, parce que la somme sur m n'est pas multiplicative ; une borne haute analytique < 2,24 est possible (30 %). »
- Le premier membre sera noté **tenu** si H_sat perd (σ* dépend de premiers arbitrairement grands : une somme infinie de produits
  eulériens, hors du cadre fini de Bombieri–Ghosh Th. 7). Si H_sat gagne, il est noté **à revoir**, et un étage 1 « σ* exact sur
  un tore fini » est proposé.
- Le second membre : la dominance d'un terme de G donne 2,2736 (§2), pas < 2,24. La voie « boîtes sur G » est renvoyée à un
  étage 1, avec son propre addendum ; rien n'est noté pour elle ici.

## 6. Contrôles

- **C-Z (seconde main)** : la même recherche sur Z_N (coefficients b, autre fonction) doit donner σ_max à 0,005 près de celui de G
  pour P = 41. Sinon, aucune lecture de P3.
- **Négatif (A₂)** : même recherche sur 6ζ(s)L(s, χ₋₃) (produit eulérien, sans zéro pour σ > 1) : aucun zéro trouvé à σ ≥ 1,05.
- **Dérive** : |σ_max(N = 2·10⁵) − σ_max(N = 10⁵)| ≤ 0,01, sinon P3 est « non concluant ».
- **Point certifié** : G_N au centre du certificat PB2 (σ = 1,855, φ de RESULT_PB2_B, autres phases nulles) est petit devant
  Σ|g n^{−σ}| (rapport < 10⁻³) ; c'est un test du code, pas une preuve.

## 7. Écarts et coûts

- La boucle chaude est en numpy vectorisé, pas en Rust (le skill le demande au-delà de 20 s) : les sommes sont regroupées par
  partie P-friable, et chaque évaluation est un produit matrice-vecteur. Écart déclaré ; port en Rust si un σ_max dépasse 10 min.
- Plafond : 6 h-cœur, priorité BelowNormal, au plus 5 processus.
- Vérification croisée : agy (autre famille) refait S et un σ_max ; producteur ≠ vérificateur.

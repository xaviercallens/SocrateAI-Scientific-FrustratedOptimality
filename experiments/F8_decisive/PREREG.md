# F8 — Vers une contribution décisive : quatre axes, boucle autoresearch (pré-enregistrement)

Date : 14 décembre 2026. Commité **avant** tout code et tout résultat de F8.

Critique reçue (propriétaire) : il manque un théorème qui ne serait pas démontrable sans ce cadre ; sinon
« vocabulaire nouveau sur des résultats connus ». Quatre cibles qui feraient une vraie avancée :
(1) conjecture de Hecke sur une classe entière de réseaux ; (2) bornes rigoureuses Φ₃ > 0 certifiées ;
(3) sup Re ρ exact pour Leech (argument sur tout le tore de Kronecker) ; (4) unicité périodique
inconditionnelle dans Lean (Poisson rang 2, Lemme 4.2, empilement).

## Méthode (style autoresearch de Karpathy)

Une métrique unique par axe. Chaque itération change **un seul** élément (hypothèse), mesure, puis
**garde** (métrique améliorée, contrôles verts) ou **rejette**. Toutes les itérations, y compris
rejetées, sont écrites dans `LOG.md` de l'axe. Un producteur, puis un vérificateur indépendant qui
cherche à réfuter. Rien n'est commité avant la vérification. Calculs lourds sur `taskset -c 2,3`.
Arithmétique rigoureuse : Arb (python-flint 0.9.0, venv `/mnt/data/xdev-cache/venv-arb`).

## Axe A1 — Conjecture de Hecke pour les réseaux pairs unimodulaires

Énoncé visé (T1) : pour tout réseau pair unimodulaire L de rang 2k, φ(L) ≤ 0 ⇔ θ_L est une forme propre
de Hecke ⇔ 2k ∈ {8, 16}.
Métrique : classe de rangs couverte par une preuve complète (∅ → {24} → tous).
Hypothèses pré-enregistrées :
- H1a (élémentaire) : θ_L n'est jamais propre pour 2k ≥ 24, car le coefficient −2k/B_k de q dans E_k n'est
  pas entier pour k ≡ 0 mod 4, k ≥ 12 (cas 12, 16 à la main ; borne |B_k/(2k)| > 1 pour k ≥ 20).
- H1b (Bohr–Davenport–Heilbronn) : pour f = E_k + g, g ∈ S_k(SL₂(ℤ)) non nul, L(f, s) a une infinité de
  zéros dans Re s > k. Preuve directe sur le tore de Bohr, ou citation (Booker–Thorne 2014 et suites).
- H1c : la normalisation Z_L(s) = Σ|x|^{−2s} ↔ L(θ_L − 1, s) ne déplace pas l'abscisse k = d/2.
Critère d'échec : si H1b n'est ni démontrable ni citable, T1 reste une conjecture ; on le dit.
Si T1 découle directement de la littérature, on le dit aussi (résolution, pas nouveauté).

## Axe A2 — Borne inférieure certifiée de Φ₃

Inégalité utilisée : m_α ≤ θ_FCC(α), donc pour tout ensemble fini S d'échelles,
Φ₃ ≥ min_L max_{α∈S} [log θ_L(α) − log θ_FCC(α)]  (L de covolume 1, θ_{L*}(α) = α^{−3/2} θ_L(1/α)).
Métrique : plus grand t certifié tel que Φ₃ ≥ t (Arb, séparation et évaluation sur un domaine réduit de
Minkowski, régions à petit minimum exclues analytiquement par θ_L(α) ≥ (α λ(L))^{−1/2}).
Hypothèses : H2a S = {1,327 ; 1/1,327} ; H2b S de 4 à 8 échelles ; H2c bissection sur la plus grande
largeur relative ; H2d paramétrage (a, b, g12, g13, g23), c résolu par det = 1.
Critère d'échec : aucun t > 0 certifié ; on rapporte le volume non couvert.
Attendu (non démontré) : t ≤ 6,85e-4 (valeur numérique de Φ₃).

## Axe A3 — Encadrement certifié de sup Re ρ pour Leech

Réduction : Z ∝ ζ(s)ζ(s−11) − L(Δ, s) ; zéro ⇔ G(s) = L(Δ,s)/(ζ(s)ζ(s−11)) = 1. Sur le tore de Bohr,
G_σ(z) = Π_p g_p(p^{−σ} z_p), g_p(x) = (1−x)(1−p^{11}x)/(1−τ(p)x+p^{11}x²). On montrera
sup Re ρ = sup{σ > 12 : 1 ∈ adhérence de G_σ(T^∞)} (Bohr + Hurwitz).
Métrique : largeur de l'encadrement certifié [σ_bas, σ_haut] (actuel : [12,6864 ; 13,412], largeur 0,73).
Hypothèses : H3a borne basse par Newton d'intervalle (Krawczyk) sur (θ₂, θ₃), queue fixée et enclose ;
H3b angles optimisés sur les premiers nombres premiers ; H3c borne haute par exclusion
dist(−log g₂, K₃ + … + disque de queue) > 0 ; H3d plus de nombres premiers explicites.
Repère heuristique (non certifié) : premier ordre 12,78 ; Kronecker F6 ]12,9 ; 13,0[.

## Axe A4 — Lean : Poisson en rang 2

Cible : sommation de Poisson sur ℤ² pour une fonction de Schwartz sur ℝ² (par Poisson 1D itéré de
Mathlib), puis transport à un réseau de rang 2 par changement linéaire ; sinon, le cas gaussien (formule
de transformation thêta en rang 2 via `jacobiTheta₂_functional_equation`).
Métrique : nombre de lemmes sans `sorry` vers la cible ; cible atteinte ou non.
Règles : Lean 4.34.1, Mathlib d13f23b7 inchangés ; `#print axioms` standard ; aucun axiome ; énoncés
publiés figés.

## Ce qui ne sera pas affirmé

Aucun niveau (A/B/C) n'est promu sans vérificateur indépendant et validation humaine. Les valeurs
flottantes restent Tier X ; seules les sorties Arb avec queues encloses sont Tier B.

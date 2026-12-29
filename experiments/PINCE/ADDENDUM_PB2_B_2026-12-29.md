# Addendum daté au PREREG `prereg/PINCE` — PB2, étage B (certificat d'un zéro complexe de NaCl), 29 déc. 2026, avant tout calcul certifié

Producteur : Claude. Le PREREG n'est pas modifié. PB2 y est figée : « avec des angles complexes, Re s₀ ≥ 1,85 pour NaCl » (pari
50/50). L'étage X (`RESULT_PB2_X.md`, V2 agy VR-27 accept_with_notes) va dans le sens de PB2, sans certificat. Ce texte fige le
protocole de l'**étage B** avant tout calcul certifié ; tag `prereg/PINCE-PB2-B`. Base : `PB/pb_stageB.py` (cas réel, accepté en
V2), le prototype d'agy (`PB/V2_agy_PB2/step4_stageB_complex_prototype.py`) et `PB/HECKE.md`.

## 0. Ce qui a été calculé avant le gel (déclaré)

Tout en flottant ou en bornes a priori, aucun calcul certifié de F :
- Étage X restreint à T* = {3, 5, 11, 17, 29, 41} (proposition d'agy, VR-27 §4) : zéro trouvé à σ = 1,85, 1,855 et 1,86 ;
  σ_C(T*) ≥ 1,8607 à N = 100 000 (graine 20261229, 65 départs). Le calcul à N = 200 000 était en cours au gel ; il sera rapporté.
- Les six sous-ensembles de T* à cinq premiers n'ont **aucun** zéro trouvé à 1,85, 1,855 ni 1,86 (N = 100 000, 49 départs).
  T* est donc le plus petit choix connu ; q = 3 335 145.
- Coûts mesurés : un Ψ_a (720 nœuds, 128 bits) coûte 0,05 s ; un Γ(s, y) d'Arb coûte 0,5 ms ; une DFT Arb de longueur q coûte
  490 s, plus que le calcul direct des thêta, donc écartée.
- Bornes a priori QERR et TAIL_U (sans thêta) pour t₀ ∈ {1, 2⁻¹², 2⁻¹⁶, 2⁻¹⁸} et 18 à 24 nœuds : d'où le choix du §2.

## 1. Cible et conséquence

NaCl, b(n) = (−1)ⁿ r₃(n). χ complètement multiplicatif, χ(p) = e^{iφ_p} pour p ∈ T*, χ(p) = 1 sinon. σ₀ = **1,855** exactement.
**Énoncé à certifier** : il existe φ ∈ (R/2πZ)⁶ tel que F_φ(σ₀) = Σ_n b(n) χ(n) n^{−σ₀} = 0.
Conséquence (`PB/literature.md`, Righetti Th. B, qui couvre |χ(p)| = 1 complexe) : σ*(NaCl) ≥ 1,855, donc PB2 est tranchée **oui**,
et la pince de NaCl passe de [1,79 ; 2,24] à [1,855 ; 2,24].

## 2. Évaluateur (figé) — `PB/pb2_stageB.py`

**Poids.** Avec x = p^{−2σ}, z = e^{iφ_p}, D_z = (1 − z²x)(1 − p z²x) :
- ℓ_p(0) = z (1 − x)(1 − p x) / D_z ;
- ℓ_p(r) = (1 − ε z² x − z x (p + 1 − ε − p x)) / D_z, ε = (−r/p), pour r ≢ 0 (mod p).

Dérivation : sur chaque chaîne n = p^j m (p ∤ m), la relation de Hecke (H) de `PB/HECKE.md` donne les séries génératrices
paire A(m)(1 − εy)/((1 − y)(1 − py)) et impaire A(pm)/((1 − y)(1 − py)) en y = z²x ; on identifie les coefficients de A(m) et de
A(pm). Tout poids d'un autre premier constant sur les deux sous-chaînes passe au travers ; le produit sur T* est donc licite.
Pour z = −1, on retrouve le poids réel de `pb_stageB.py`. C'est le facteur local d'agy (même polynôme), re-dérivé ici
indépendamment. ∂ℓ/∂φ = i z ∂ℓ/∂z.

**Mellin.** Comme `pb_stageB.py` (NaCl), avec :
- t₀ = 2⁻¹⁶ (exact), N = 4 589 368 termes directs, queue TAIL_D ;
- U = 160·4q²/π ;
- 20 nœuds de Gauss–Legendre par segment dyadique [u, 2u], soit 36 segments et 720 nœuds, avec la borne QERR de Trefethen à ρ = 4 ;
- 128 bits.

Les bornes (TAIL_D, TAIL_U, QERR) sont celles de `pb_stageB.py`, appliquées aux modules des poids complexes (Wmax = Π max_r |ℓ_p(r)|,
SAW = Π Σ_b |ℓ̂_p(b)|), recalculées pour chaque φ et pour chaque poids dérivé.

**Cache.** Ψ_a = Σ_k w_k θ₃(1 + 2a/q + i t_k)³ ne dépend pas de φ. On le calcule une fois pour a ≤ (q − 1)/2. Ψ_{q−a} = conj(Ψ_a)
pour σ réel, car θ₃(−τ̄) = conj θ₃(τ) et θ₃ est de période 2. Le côté direct est mis en cache par classe n mod q. Chaque évaluation
de F ou de ∂F/∂φ_p coûte alors O(q).

## 3. Certificat (figé)

- **Départ** : `PB/pb2_start.py 3,5,11,17,29,41 1.855 … 200000`. On cherche un zéro flottant de F_N depuis le départ réel (toutes
  les phases à π). On retient la paire (p_i, p_j) de plus petit ‖J⁻¹‖_∞. Les quatre autres phases sont arrondies à 10⁻⁶ et figées.
- **Newton** : au plus 8 pas en Arb (milieux) sur la paire, sans autre réglage.
- **Krawczyk 2D** sur la boîte x₀ ± r, avec r essayé dans l'ordre 10⁻⁶, 10⁻⁵, 10⁻⁴. Le premier succès est le certificat :
  K(X) = x₀ − R F(x₀) + (I − R J(X))(X − x₀) strictement intérieur à X, avec R = J(x₀)⁻¹ (milieux), J(X) calculé en Arb sur la boîte.
  Cela prouve l'existence (et l'unicité dans X) d'un zéro de (Re F, Im F).
- Si les trois r échouent : **non certifié**. Aucun autre σ₀, T ni départ n'est essayé dans ce lot ; tout nouvel essai fera
  l'objet d'un nouvel addendum.

## 4. Contrôles (exécutés avant le certificat ; un échec arrête le lot sans verdict)

`python -I pb2_stageB.py controls …` :
- **C-chain** : identité des chaînes, exacte, à s et z complexes génériques, pour p = 3, 5, 11 et ε = ±1.
- **C-fourier** : W(n) par CRT égal au produit direct.
- **C-direct** : T = {3, 5, 11}, angles génériques. À s = 6 (somme directe à N = 3 000, queue ≤ 10⁻¹¹) et à s = 3,5 (N = 40 000),
  l'écart doit être sous la borne de queue rigoureuse.
- **C-deriv** : dérivée analytique contre différence centrée.
- **C-t₀** : même valeur à t₀ = 1 et t₀ = 2⁻⁶ à σ = 1,70.
- **C-conj** : la symétrie du cache est vérifiée directement sur 12 valeurs de a de T*.
- **C-pos** : bout en bout sur T = {3, 5, 11}, σ = 1,70 (le cas d'agy), un zéro non réel certifié par Krawczyk.
- **C-false** : le même test centré à 0,05 rad du zéro (boîte de rayon 10⁻³) doit échouer.
- **Mutants** : `PB2_MUTANT=realD` (D sans z²) et `PB2_MUTANT=conj` (z remplacé par z̄) doivent faire échouer C-chain ou C-direct.

## 5. Prédictions et bras faux

- **Prédiction** : le certificat réussit avec r ≤ 10⁻⁵. Probabilité 75 %. Le centre certifié est à moins de 0,01 rad du départ
  flottant, et |F| au départ est < 10⁻².
- **Bras concurrent** : le zéro flottant est un artefact de troncature ou de lissage ; la vraie F_φ sur T* n'a pas de zéro à 1,855.
  Ce bras gagne si Newton ne converge pas (|F| final > 10⁻³) et qu'aucun Krawczyk ne réussit. Il ne prouve rien de négatif :
  il dit seulement que cette voie échoue.
- Un échec avec Newton convergé (|F| < 10⁻⁸) mais Krawczyk refusé est lu comme un défaut de conditionnement, pas comme le bras
  concurrent.

## 6. Coût

Le plafond est de 40 h-cœur pour la table et le certificat, sous le plafond de 72 h-cœur du lot. Le premier bloc de 20 000 a est
chronométré ; si son temps par a fois (q − 1)/2 dépasse 40 h-cœur, on s'arrête et on chiffre. Le calcul tourne à `nice 19` sur
au plus 4 cœurs de la machine partagée.

## 7. Écart déclaré au brief

Le brief demande des boucles chaudes en Rust. Ici, la boucle chaude est la fonction thêta d'Arb (FLINT, en C), appelée depuis
Python : la certification exige Arb et ce code-là, et un thêta en flottant Rust ne serait pas certifié. Le Rust n'est pas utilisé
dans ce lot.

## 8. Vérification V2 (agy, autre famille de modèles)

1. Re-dériver le facteur local et C-chain avec son propre code.
2. Recalculer indépendamment 500 entrées Ψ_a tirées au hasard, plus a = 0 et a = (q − 1)/2, puis vérifier le recouvrement des boules.
3. Recalculer le côté direct, et refaire Krawczyk à partir de la table publiée.
4. Auditer les bornes et ce protocole.

La table, environ 200 Mo, n'est pas versionnée : elle est régénérable, et seules ses empreintes SHA-256 sont publiées.

## 9. Ce qui ne sera pas dit

- Aucun « σ_C = 1,86 » : le certificat porte sur σ₀ = 1,855 et sur T* seulement.
- Rien sur le tore entier, ni sur CsCl ou ZnS.
- Rien dans `paper/` sans l'accord écrit de Xav.

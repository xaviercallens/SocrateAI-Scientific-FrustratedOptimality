# RESEARCH_DIRECTIONS.md

## 1. Optimalité frustrée : deux indices

- **Géométrique** : une dimension est non frustrée si une seule configuration minimise
  l'énergie pour tout potentiel complètement monotone (2 conditionnel, 8, 24).
- **Arithmétique** : φ(L) = sup{Re ρ : ζ_L(ρ) = 0} − d/2, avec ζ_L(s) = Σ |x|^{-2s}.
  - A2 : ζ_A2 ∝ ζ_{Q(√−3)}(s). φ ≤ 0 sans condition ; φ = −1/2 sous GRH.
  - E8 : ζ_E8 ∝ ζ(s)ζ(s−3). φ ≤ 0 sans condition ; φ = −1/2 sous RH.
  - Leech : φ ≥ 0,37 (certifié, F1).
- **Question ouverte** : quels réseaux de petite dimension ont φ ≤ 0 ? Conjecture de
  travail (Tier C) : exactement ceux dont la série thêta est une forme propre de Hecke
  (pas une combinaison). À tester sur D4, K12, réseaux de Barnes–Wall.

## 2. Corollaires conditionnels (fichier `D5D6Uniqueness.lean`, section du papier)

- D5 : zéros de l'énergie de Riesz de A2 sur une seule droite (RH + GRH χ₋₃).
- D6 : zéros de E8 sur deux droites (RH seul).
- Le réseau carré vérifie aussi D5 : ce n'est pas une signature d'optimalité.

## 3. Unicité

- U1 (L) : unicité parmi les réseaux, Montgomery 1988 + Bernstein.
- U2 (conditionnel) : unicité parmi les configurations périodiques, via égalité dans la
  borne LP + Fejes Tóth. Déjà publié par Faulhuber–Petersen
  (arXiv:2611.06278) : ne pas revendiquer.
- U3 (prouvé) : pas d'unicité en général — joints de grains entre deux demi-plans tournés.
- U4 (C) : l'unicité correcte porte sur la corrélation de paires.

## 4. Corollaires des annonces d'OpenAI (12 déc. 2026, non vérifiés hors fichiers Riemann)

- Schanuel ⇒ e et π algébriquement indépendants (annexe pédagogique).
- abc explicite ⇒ Fermat effectif, Brocard, premiers non-Wieferich.

## 5. La « bonne définition » d'Alpöge (en attente de publication)

- Intuition retenue : chtoucas absolus sur Spec ℤ (seul item sans fichier dans
  l'archive du 7 déc.). La dérivation arithmétique (δ-anneaux) en est l'ombre :
  δ(x) = (φ(x) − xᵖ)/p.
- Échelle `LadderE1.lean` : Stepanov–Bombieri sur F_q[X], lemme clé
  `derivative(a · bᵖ) = derivative(a) · bᵖ`.
- Spécification `MultiplicityEngine` (E2) : multiplicité m ≈ √x à tous les premiers
  pour un coût linéaire en m.
- Budget : 1 jour maximum avant publication ; ensuite lecture de la définition avec E2
  comme grille.

## 6. Pistes ouvertes à F1

- Étendre la recherche (t ≤ 200) : **fait**, 14 zéros certifiés (`certificate_ext.json`), Re ρ entre 12,0146 et 12,459 ; pas de conclusion sur sup Re ρ.
- Borne supérieure numérique Re ρ ≤ 13,411 (dominance du terme n = 2, `dominance.py`), à certifier.

### Verdict F1-rev (partiel, 14 déc. 2026 ; détails : `literature/F1_revue.md`)
**Partiel.** Existence de zéros dans Re s > 12 : attendue (Davenport–Heilbronn, Bohr ; Strömbergsson–Södergren pour presque tout réseau, arXiv:1305.1333). Aucun article trouvé sur le Leech ; Steuding 2007 écrit que rien de précis n'est connu. Valeurs explicites et certificat : non trouvés. Sans zbMATH/MathSciNet : à confirmer.

**Corrigé par F4 (16 déc. 2026 ; `literature/F4_revue.md`, `literature/F4_VERIFY.md`, LL-13).** « Aucun article trouvé sur le Leech » était faux : l'existence d'une infinité de zéros dans Re s > 12 est démontrée par Nakamura–Pańkowski (*J. Math. Anal. Appl.* 433 (2016), cor. 1.6) ; Proskurin (*Zap. Nauchn. Semin. POMI* 404 (2012)) a calculé 3,2·10⁶ zéros (Im s ≤ 1 845 107, parties réelles dans [11,13 ; 12,85]), non certifiés, sans table. Restent à nous, dans la limite des recherches : les certificats Arb de zéros explicites, la borne certifiée 13,412, l'encadrement certifié de sup Re ρ. Verdict recommandé : « partiellement connu ».
- Formaliser en Lean le corollaire de Bohr (infinité de zéros) à partir d'un zéro.
- Lien avec Strömbergsson–Södergren (sup des parties réelles pour un réseau aléatoire) :
  Leech se comporte-t-il comme un réseau générique ? **F3 (Tier C) : non.** En unités σ/24 il est entre 0,529 et 0,559, soit
  environ le 6e à 12e percentile de la loi limite (médiane 0,83) ; voir `experiments/F3_generic_prediction/README.md`.

## 7. Feuille de route du 19 décembre 2026 (du plus modeste au plus novateur)

Chaque étape : préenregistrement (tag `prereg/…`) avant calcul, entrée dans `RESULTS_LOG.md`, demande de vérification explicite, aucun tier posé par le producteur.

1. **Hygiène et appel aux relecteurs** (fait ce jour) : README, journal des résultats, appel humains et agents, `repro/lean_certify.sh`, `lean/CERTIFICATION.md`.
2. **Vérification inter-familles** : protocole `VERIFICATION_REQUESTS.md` (quels fichiers, quelles commandes, quel format de verdict), prêt pour le retour du quota Gemini et pour une autre machine ou un autre modèle ; première famille déjà passée = même famille seulement.
3. **Lean** : factorisation du damier (en cours), puis le cas triangulaire √3×√3 ; ensuite les tiers A seulement après la vérification.
4. **Encadrer σ_B** (l'abscisse au-delà de laquelle il n'y a plus de zéros rebelles) entre 3/2 et environ 2,29 : borne haute rigoureuse par dominance (Arb, énoncé Lean), borne basse par les zéros certifiés. Peu novateur, propre et rapide.
5. **Certifier d'autres zéros** : F30 a quatre zéros de `pent2` ; viser le zéro de CsCl à σ ≈ 2,01 (borne basse de σ_B pour CsCl) et un zéro de `col`.
6. **Règle d'existence par le tore de Bohr** (F31, exploratoire) : si σ_B calculé sur le tore s'accorde avec le sup Re observé sur les sept matériaux, préenregistrer des prédictions sur des matériaux nouveaux.
7. **Élargir au-delà des cristaux ordinaires** : quasi-cristaux (la chaîne de Fibonacci est déjà dans le dépôt), dimensions 4 et plus (E8, Leech), ordres de charge aléatoires. Une prédiction de σ_B qui tient sur des matériaux très différents serait la pièce la plus convaincante.

**À ne pas faire.** Présenter la règle des intervalles musicaux (zéros près de k·2π/log(n₂/n₁)) comme une nouveauté : son noyau est le principe classique des deux exponentielles dominantes (revue : `experiments/LIT_REVIEW_2026-12/HARMONIC.md`), le test décisif sur `col` a échoué, et la part nouvelle éventuelle (décalage d'un demi-battement pour des signes égaux) est numérique et en flottant. L'image des cordes et de la musique reste une explication, pas un résultat.

### Avancement au 19 décembre 2026 (soir)
Fait (tout en B/A proposé, vérification inter-familles due) : étapes 1-3 ; point 4 pour NaCl et `col` (F32 dominance, F33 tore de Bohr) ; F34 négatif pour CsCl et la blende ; F37 pilote (comptes de zéros du sel pour t ≤ 28,1, prédiction tenue) et extension à t ≤ 100,6 en cours ; F38 infinité de zéros sous hypothèses explicites (Lean `Harmonic.InfiniteZeros`) ; Lean `Checkerboard` et `Triangular`. Prochains, du plus modeste au plus ambitieux : (a) retirer l'hypothèse de sommabilité de r₃ (Lean `R3Summable`, en cours) ; (b) lemme de retour syndétique pour la densité relative des zéros ; (c) F37 à t ≤ 200 puis `pent2` (demi-battement, tour séparé) ; (d) tore de Bohr avec bornes couche par couche (nouveau préenregistrement) pour CsCl et la blende ; (e) prédictions préenregistrées sur matériaux nouveaux ; (f) quasi-cristaux, dimensions ≥ 4.

## 8. Application quantique : codes de grille bosoniques multimodes (GKP) & Axe A2-Sp (design, 14 déc. 2026)

- **Dualité exacte (Tier L) :** dans l'espace de phase $\mathbb{R}^{2m}$ de $m$ modes bosoniques, le dual symplectique $\Lambda^\perp = J\Lambda^*$ d'un code stabilisateur GKP (Gottesman–Kitaev–Preskill 2001 `quant-ph/0008040` ; Conrad–Eisert–Arzani *Quantum* 6, 648 (2022) `arXiv:2109.14645` ; Royer–Singh–Girvin *PRX Quantum* 3, 010335 (2022) `arXiv:2201.12337`) a exactement la même série thêta que le dual euclidien $\Lambda^*$ car $J \in O(2m) \cap \mathrm{Sp}(2m,\mathbb{R})$. L'involution de Poisson $\theta_{\Lambda^\perp}(\alpha) = D\,\alpha^{-m}\,\theta_\Lambda(1/\alpha)$ relie donc exactement les régimes logique ($\Lambda^\perp$) et stabilisateur ($\Lambda$) par échange $q \leftrightarrow p$.
- **Dimensions paires $d = 2m$ :** $m = 1$ ($A_2$, $\Phi_2 = 0$, Tier L Montgomery 1988) ; $m = 2$ ($D_4$, $\Phi_4^{[1/8,8]} \approx 8{,}54 \times 10^{-15}$ dans `frustopt` U3 Tier X ; note : Luo–Wei `arXiv:2609.37615`, 29 sept. 2026, prépublication non relue, annonce $\Phi_4 = 0$ parmi les réseaux) ; **$m = 3$ ($d = 6$, première dimension paire frustrée)** : $E_6$ non isodual $\implies E_6 \notin \mathcal{L}_6^{\mathrm{Sp}}$ et $\Phi_6^{\mathrm{amb,Sp}} \ge \Phi_6 > 0$ (Tier L/C), tandis que la frustration intrinsèque $\Phi_6^{\mathrm{Sp}}$ sur $\mathcal{L}_6^{\mathrm{Sp}}$ reste ouverte (Tier C) ; $m = 4$ ($E_8$) et $m = 12$ ($\Lambda_{24}$) vérifient $\Phi = 0$ (CKMRV 2022, Tier L).
- **Axe A2-Sp (design uniquement, bloqué porte humaine) :** étendre la méthode de certification Arb de l'Axe A2 ($\Phi_3 \ge t > 0$, `experiments/F8_decisive/PREREG.md`) à $\Phi_6^{\mathrm{amb,Sp}} \ge \Phi_6 \ge t_6 > 0$, et tester numériquement $\Phi_6^{\mathrm{Sp}}$ dans `rust/frustopt` via la paramétrisation de Siegel sur $\mathbb{H}_3$ ($12$ paramètres réels au lieu de $20$). Spécification complète : `experiments/F8_decisive/DESIGN_AXE_A2_BOSONIC_GKP.md` ; brouillon LaTeX : `paper/draft_bosonic_gkp_application_fr.tex` ; lien programme quantique : `xaviercallens/SocrateAI-Scientific-QuantumComputing#1` (QC Stream 2 — W2).
- **Veille 3D (automne 2026, prépublications non relues) :** noter `arXiv:2609.17356` (Luo–Wei, 15 sept. 2026) et `arXiv:2612.01679` (2 déc. 2026) sur la conjecture de Sarnak–Strömbergsson 3D (FCC vs BCC) avant toute affirmation de nouveauté autour de l'Axe A2.


# F7 — Solveur d'optimisation frustrée à double échelle (pré-enregistrement)

Date : 14 décembre 2026. Ce fichier est commité **avant** le code et avant tout résultat.

## Objet

Un crate Rust `rust/frustopt` (sans dépendance externe) qui calcule, pour une famille d'objectifs
indexée par une échelle α > 0, le profil de frustration et l'indice de frustration
Φ = inf_x sup_α [ log E_α(x) − log m_α ], où m_α = inf_x E_α(x).

Cas principal : E_α(L) = θ_L(α) = Σ_{x∈L} exp(−π α |x|²) sur les réseaux de covolume 1 de R^d.
Double échelle (mathématique, sans physique) : pour covol(L) = 1, θ_L(α) = α^{−d/2} θ_{L*}(1/α).
Conséquence utilisée par le solveur : r_L(α) = r_{L*}(1/α), donc on n'évalue jamais θ que pour α ≥ 1,
sur L et sur L*.

## Cas d'usage et critères (fixés d'avance)

| Id | Cas | Attendu | Critère d'échec (bug) |
|---|---|---|---|
| C0 | contrôle de dualité : θ_L(2) direct vs 2^{−d/2} θ_{L*}(1/2) direct (grand rayon), 5 réseaux, d = 2, 3, 4 | égalité | écart relatif > 1e-10 |
| U0 | jouet exact : E_t(x) = (1−t)\|x−a\|² + t\|x−b\|² (déficit additif), t ∈ [0,1] | Φ = \|a−b\|²/4, atteint au milieu | écart > 1e-6 |
| U1 | réseaux, d = 2 | Φ₂ = 0, argmin hexagonal (Montgomery 1988, Tier L) | Φ₂ > 1e-6, ou argmin non hexagonal |
| U2 | réseaux, d = 3 | Φ₃ > 0 (théorème d'obstruction : FCC dense, son dual BCC ne l'est pas) | Φ₃ < 1e-6 |
| U2b | d = 3 : minimiseur intérieur de θ pour α ∈ [1, 8] | à rapporter ; conjecture de Sarnak–Strömbergsson : FCC | rien (observation, Tier X) |
| U3 | réseaux, d = 4 | à rapporter : valeur de Φ₄ et F(D4) | rien (observation, Tier X) |
| U4 | Epstein ζ par découpage double échelle (s réel) : Z_{Z²}(2) = 4ζ(2)β(2), Z_{Z²}(1/2) = 4ζ(1/2)β(1/2) | 6.0268120…, −3.9002… | écart relatif > 1e-8 |

## Méthode numérique (fixée d'avance)

- θ par énumération de Fincke–Pohst sur la décomposition de Cholesky de la matrice de Gram ; rayon
  R² = 40/(π α) (terme négligé < e^{−40} par point) ; f64 ; **Tier X**, aucune certification.
- m_α : Nelder–Mead multi-départs (candidats connus + départs pseudo-aléatoires à graine fixe) sur les
  matrices de Gram de déterminant 1, pour α sur une grille géométrique de 33 points dans [1, 8].
- Φ : Nelder–Mead multi-départs sur max_α max(r_L(α), r_{L*}(α)) sur la même grille ; on rapporte
  aussi r à α = 16 pour vérifier que la grille suffit.
- Toute valeur F(L) calculée est une borne supérieure de Φ **si** m_α est le vrai minimum ; si
  l'optimisation intérieure manque le minimum global, Φ est sous-estimé. Cette limite sera écrite.
- Exécution avec `taskset -c 2,3`.

## Ce qui ne sera pas affirmé

Aucune valeur numérique ne sera présentée comme démontrée. Le théorème d'obstruction est une preuve
humaine (Tier C) qui s'appuie sur les empilements de réseaux les plus denses connus (Tier L : Gauss,
Korkine–Zolotarev, Blichfeldt) ; il est probablement connu (cf. Sarnak–Strömbergsson 2006) et sa
nouveauté n'est pas revendiquée.

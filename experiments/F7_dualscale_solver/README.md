# F7 — Solveur d'optimisation frustrée à double échelle : résultats

Pré-enregistrement : `PREREG.md` (commit `45094b6`, avant le code). Code : `rust/frustopt` (Rust, sans
dépendance). Reproduction : `cd rust/frustopt && cargo test --release && cargo build --release`, puis
`target/release/frustopt <control|toy|dualtoy|obstruct|epstein|lattice D|refine3>` (sorties `out_*.txt`).
Tous les nombres sont en virgule flottante : **Tier X**. Aucune certification.

## Critères pré-enregistrés

| Id | Attendu | Obtenu | Verdict |
|---|---|---|---|
| C0 dualité θ_L(2) = 2^{−d/2} θ_{L*}(1/2), 6 réseaux | écart < 1e-10 | ≤ 9,3e-15 | réussi |
| U0 jouet exact | Φ = 2,5 | 2,5 (erreur 8e-15), argmin (1,5 ; 0,5) | réussi |
| U1 d = 2 | Φ₂ = 0, hexagonal | 4,4e-16, argmin hexagonal (contact 6) | réussi |
| U2 d = 3 | Φ₃ > 1e-6 | 6,823e-4 (grille pré-enregistrée, 33 points) ; 6,845e-4 (grille raffinée : 121 points sur [1,2] + 40 sur [2,8]) | réussi |
| U2b minimum intérieur, d = 3, α ∈ [1, 8] | à rapporter | log θ_FCC − log m_α ≤ 2,7e-15 sur 161 points | FCC partout (Tier X) |
| U3 d = 4 | à rapporter | Φ₄ ≈ 8,5e-15, argmin D4 ; F(A4) = 1,6e-2 | D4 partout (Tier X) |
| U4 Epstein, découpage double échelle | écart < 1e-8 | 0 et 3,4e-16 | réussi |

Ajouts hors pré-enregistrement (signalés comme tels) :
- **U5** jouet double échelle E_α(R) = R/√α + √α/R, fenêtre [1/A, A] : Φ_A = ln cosh(½ ln A) à 3e-15 près,
  argmin au point autodual R = 1 (A = 2, 8, 64).
- **Obstruction** (`out_obstruct.txt`) : pour les réseaux les plus denses A2, A3, D4, D5, E6, E7, E8 ramenés
  au covolume 1, le dual a la même norme minimale et le même nombre de contact en dimensions 2, 4, 8,
  pas en dimensions 3, 5, 6, 7.
- **Compromis en dimension 3** (`out_refine3.txt`) : le minimax converge vers le réseau de Gram
  [[a,−½,½],[−½,a,b],[½,b,a]], a = (1+√2)/2, b = (√2−1)/2, det 1, contact 8, isodual : UᵀGU = G⁻¹ pour U = [[−1,−1,0],[−1,−1,1],[0,1,0]] (unimodulaire), vérifié exactement dans ℚ(√2).
  Après changement de signe du troisième vecteur, c'est exactement la Gram du réseau **m.c.c.** du catalogue
  Nebe–Sloane (« mean-centered cuboidal », réseau isodual le plus dense en dimension 3 ; Conway–Sloane,
  J. Number Theory 48, 1994) ; isométrie exacte avec la Gram du catalogue ; premières couches 8, 4, 2 identiques.
  F(m.c.c.) = 6,8454e-4, atteint en α = 1,327 et 1/α = 0,753 ; F(FCC) = F(BCC) = 9,511e-4.
- **Epstein, FCC contre BCC** : Z_FCC(3/4) = Z_BCC(3/4) (point fixe s = d/4 de l'équation fonctionnelle) ;
  BCC est plus bas pour s ∈ {0,25 ; 0,5}, FCC pour s ∈ {1,25 ; 2 ; 3 ; 4 ; 6}.

## Limites

- Vérification indépendante (agent relecteur, 14 déc.) : preuves confirmées ; corrections de chiffres et de formulation appliquées au papier.
- Φ calculé dépend de la grille (écart 2e-6 entre 33 et 161 points) et de la fenêtre [1/8, 8] ; au-delà,
  r ≤ 3e-13 pour le compromis.
- m_α est un minimum **numérique** (Nelder–Mead multi-départs). S'il manque le minimum global, Φ est
  sous-estimé. Le cas d = 3 (FCC partout) et d = 4 (D4 partout) sont des observations, pas des preuves.
- L'identification compromis = m.c.c. est numérique (Gram à 1e-9, couches de θ) ; la coïncidence entre le
  compromis minimax de θ et le réseau isodual le plus dense n'est ni démontrée ni, à notre connaissance,
  publiée (recherche non exhaustive).
- Le théorème d'obstruction (Φ_d > 0 en d = 3, 5, 6, 7) est une preuve humaine (Tier C) qui s'appuie sur la
  classification des réseaux les plus denses (Tier L) ; il est probablement connu.

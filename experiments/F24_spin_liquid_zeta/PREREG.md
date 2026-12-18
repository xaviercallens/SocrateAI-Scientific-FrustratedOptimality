# F24 preregistration: exact pair-distance zetas of 2D & 3D quantum spin-liquid lattices and diamond `J_1`–`J_2` minimax (`FD-PQL3`)

Written 2026-12-18, before any F24 execution. Producer: Google Antigravity (Gemini), First Wave of
`program/FRONTIER_DIRECTIONS_2026-12.md` (PR #3). Base repo HEAD: `eb944f0`.
**Status: frozen upon commit tagged `prereg/F24`.** Both this file and `E1/f24_spin_liquid.py` are committed before
the first run (`AGENTS.md` Rule 5).

Rules unchanged (`AGENTS.md`): producer ≠ verifier (Rule 2); **no tier promotion by an AI** (Rule 3); **no novelty
claim** prior to `LL-13` zbMATH audit ("novelty not established"); errors logged in `LL.md` (Rule 6); strict
anti-numerology (Rule 7). Per `F18/PREREG.md` §8, Proskurin (2015/2016) and Borwein–Glasser–McPhedran–Wan–Zucker
(*Lattice Sums Then and Now*, 2013) have not been read in full; any identity reproduced here is verified in exact
arithmetic without claiming priority.

## 0. Question (`FD-PQL3`)

`F18` (`RESULT.md`, verified `eb944f0`) classified periodic 1D and 2D (`ℤ[i], ℤ[ω]`) configurations with Euler-type
pair-distance zetas `Z_P(s) = D(s) S_O(s)`, noting that `honeycomb`, `kagome`, and `Lieb` are all Euler-type.

Here we extend the exact arithmetic pair-zeta computation to canonical **2D and 3D quantum spin-liquid (QSL),
flat-band, and close-packed crystals**, and test directly whether pair-zeta factorization correlates with **magnetic
geometric frustration** (e.g., non-bipartiteness / Pauling residual entropy) or is **orthogonal** to it.

## 1. Conventions & exact crystal catalog

For a periodic crystal `P = ⋃_{j=1}^k (Λ + v_j)` with integer-valued squared distances `Q(x)` (fixed scaling per
crystal):
`Z_P(s) = (1/k) Σ_{i,j} Σ_{x ∈ Λ, x + v_j − v_i ≠ 0} Q(x + v_j − v_i)^{-s} = Σ_{n ≥ 1} a_P(n) n^{-s}` (`a_P(n) ∈ ℚ_≥0`).
Every crystal's basis size `k`, minimum nonzero squared norm `d_min²`, and coordination number `z` are asserted in code.

### 2D crystals (`M = 2000`, compared against `S_{ℤ[i]} = 4 ζ_{ℚ(i)}` and `S_{ℤ[ω]} = 6 ζ_{ℚ(√−3)}`)
- Controls (from `F18`): `honeycomb` (`k=2, z=3`, `ℤ[ω]`), `kagome` (`k=3, z=4`, `ℤ[ω]`), `Lieb` (`k=3, z∈{2,4}`, `ℤ[i]`).
- New 2D QSL crystals (exact rational embeddings):
  1. `maple-leaf` (`1/7`-depleted triangular, `(ℤ[ω]/(2+ω)) \ {0}` with `N(a+bω)=a²+ab+b²`, `k=6, z=5`, frustrated).
  2. `CaV4O9` (`1/5`-depleted square, `(ℤ[i]/(2+i)) \ {0}`, `k=4, z=3`, bipartite).
  3. `Shastry-Sutherland` (two exact orthogonal-dimer `p4g` realizations in `ℤ[i]`: `x = 1/6` on `6ℤ×6ℤ`, `k=4`, 1 dimer `d²=8` + 4 inter-dimer `d²=10`; and `x = 1/8` on `8ℤ×8ℤ`, `k=4`, 1 dimer `d²=8` + 4 inter-dimer `d²=20`, frustrated).
  4. `square-octagon` (`4.8²` on `5ℤ×5ℤ`, `R = {(1,0),(4,0),(0,1),(0,4)}`, `k=4`, 2 bonds `d²=2` + 1 bond `d²=4`, bipartite).

### 3D crystals (`M = 1200`, exact integer `ℤ³` or integer quadratic form `Q`)
- Note: in 3D, `Z_{SC}(s) = Σ_{n≥1} r_3(n) n^{-s}` is **not** an Euler product (weight-`3/2` modular form; Proskurin
  2012 reports zeros in `Re s > 3/4`). Therefore in 3D we test:
  (a) **relative SC-factorization**: whether `a_P / a_{SC}` (exact Dirichlet quotient) is a finite Dirichlet polynomial
      supported on `2^m` (`n ≤ M`);
  (b) **3D cubic residue-basis membership**: whether `Z_P(s)` lies in the exact `ℚ`-span of `{4^{-j s} Z_{SC}, 4^{-j s} Z_{FCC}, 4^{-j s} Z_{BCC}}`, or the mod-8 Gauss basis `{Z_{SC}, S_r(s) = Σ_{n ≡ r mod 8} r_3(n) n^{-s} : r ∈ {1,2,3,5,6}}` and their `4^{-s}`/`16^{-s}` shifts — plus exact `δ_R` parity-orbit invariance mod `L`!
- Bravais / close-packed controls: `SC` (`k=1, z=6, d²=1`), `BCC` (`k=2, z=8, d²=3`), `FCC` (`k=4, z=12, d²=2`), `HCP` (`k=2, z=12, d²=9`, `Q = x²+xy+y²+6z²`).
- 3D QSL / flat-band crystals (cubic `ℤ³` sublattices):
  1. `diamond` (`(4ℤ)³`, `k=8, z=4, d²=3`, bipartite; hosts spiral spin liquid for `J_2/J_1 > 1/8`).
  2. `pyrochlore` (`(4ℤ)³`, `k=16, z=6, d²=2`, frustrated spin ice, Pauling entropy `½ ln(3/2) ≈ 0.2027`).
  3. `Laves_K4` (hyperoctagon / `srs`, `I4_132` 8a in `(4ℤ)³`, `k=8, z=3, d²=2`, chiral; bipartiteness checked exactly over `(ℤ/2)³` Bloch parities in code).
  4. `hyperkagome` (`Na_4Ir_3O_8`, `P4_132` 12d in `(4ℤ)³`, `pyrochlore \ trillium`, `k=12, z=4, d²=2`, frustrated corner-sharing triangles).
  5. `trillium` (`MnSi`, `P2_13` 4a at ideal `x = 1/8` in `(4ℤ)³`, `k=4, z=6, d²=6`, frustrated corner-sharing triangles).
  6. `ReO3_O` (3D corner-sharing octahedra, `O`-site of perovskite, `(2ℤ)³`, `k=3, z=8, d²=2`, frustrated).
  7. `Lieb_3D` (`ReO_3` with `B`-site `(0,0,0)` added, `(2ℤ)³`, `k=4, z∈{2,6}, d²=1`, bipartite flat-band).
  8. `hyperhoneycomb` (`β-Li_2IrO_3`, `Fddd` 16g in `4ℤ×4ℤ×24ℤ`, exact `Q = 6x² + 6y² + z²`, `k=16` conventional, `z=3, d²=16`, bipartite, verified by Bloch 2-coloring + `120°` angle check).

### Note on exact `δ_R` proof vs finite `M = 1200`
For every 3D cubic lattice `P ⊂ ℤ³` periodic mod `q ∈ {2, 4}`, `a_P(n)` depends strictly on `δ_R(v mod q)` summed over
integer vectors `v ∈ ℤ³` with `|v|² = n`. We compute the exact `ℚ`-linear decomposition into the parity-orbit sums
`T_type(s) = Σ_{v ∈ type} |v|^{-2s}` (`mod 2` and `mod 4`) AND cross-check via brute-force enumeration up to `M = 1200`.

### Part 3: Diamond `J_1`–`J_2` spiral spin-liquid minimax (Bergman et al. 2007)
For classical Heisenberg spins on the diamond lattice (`J_1 = 1` on the 4 NN bonds `d²=3`, `J_2 = α` on the 12 NNN bonds
`d²=8` in `(4ℤ)³`), compute the lower Luttinger–Tisza eigenvalue `λ_-(q; α)` on a uniform 3D Brillouin-zone grid (`25³`
and refined `41³` in the irreducible octant `[0, π]³`), verify the transition threshold `α_c = 1/8` (Néel `q = (0,0,0)`
for `α ≤ 1/8`, degenerate 2D spiral surface for `α > 1/8`), and compute the minimax-optimal wavevector `q*` minimizing
`max_{α ∈ [0, 0.5]} (λ_-(q; α) − min_{q'} λ_-(q'; α))` (measuring the frustration index of choosing a single spiral
wavevector across unknown `J_2/J_1`).

## 2. Preregistered hypotheses & controls

- **H0 (controls — must all pass; failure aborts F24):**
  - `C0a`: 2D `F18` controls reproduced identically up to `M = 2000`: `honeycomb` `D = (1 + 3^{-s})/2`, `kagome`
    `D = (2 + 4^{-s})/3`, `Lieb` `D = (2 + 4^{-s})/3`.
  - `C0b`: All geometric assertions (`k`, `d_min²`, `z`, and `120°` angles for `Laves_K4` & `hyperhoneycomb`, plus
    `trillium ⊔ hyperkagome == pyrochlore` as sets mod 4) pass exactly.
  - `C0c`: `Z_{diamond}(s) = 4^{-s} Z_{FCC}(s) + Z_{BCC}(s) − 4^{-s} Z_{SC}(s)` holds identically for all `n ≤ 1200`.
  - `C0d`: Exact `r_3(n)` check: `r_3(1)=6, r_3(2)=12, r_3(3)=8, r_3(4)=6, r_3(5)=24, r_3(6)=24, r_3(7)=0`.
  - `C0e`: Diamond Luttinger–Tisza verifies `q = 0` is minimal at `α = 0.1 < 1/8` (energy `−4 + 12 α`) and strictly
    non-minimal at `α = 0.2 > 1/8`, with degeneracy condition matching Bergman et al. (2007).
- **H1 (2D difference-set predictions):**
  - `maple-leaf` is exact Euler-type: `Z(s) = ((5 + 7^{-s})/6) S_{ℤ[ω]}(s)` (zeros of `D` at `Re s = −log 5 / log 7 < 0`).
  - `CaV4O9` (`1/5`-depleted square) is exact Euler-type: `Z(s) = ((3 + 5^{-s})/4) S_{ℤ[i]}(s)` (zeros at `Re s = −log 3 / log 5 < 0`).
  - `Shastry-Sutherland` (both `x = 1/6` and `x = 1/8`) and `square-octagon` (`4.8²`) are **NOT** Euler-type (`Π_2` false,
    and Dirichlet quotient `a_P / s_{ℤ[i]}` has nonzero terms outside divisors of `N(μ)`).
- **H2 (2D orthogonality with magnetic frustration):**
  Both frustrated (`kagome`, `maple-leaf`) and bipartite (`honeycomb`, `Lieb`, `CaV4O9`) lattices appear in the
  Euler-type class, AND both frustrated (`Shastry-Sutherland`) and bipartite (`square-octagon`) lattices appear in the
  non-Euler-type class — proving Euler-type is **not** equivalent to unfrustrated bipartiteness in 2D.
- **H3 (3D cubic exact decompositions):**
  Test `pyrochlore`, `Laves_K4`, `hyperkagome`, `trillium`, `ReO3_O`, `Lieb_3D` for exact factorization in terms of
  `Z_{SC}, Z_{FCC}, Z_{BCC}` (and `2^{-s}, 4^{-s}` shifts) for all `n ≤ 1200`, and report any **relative-Euler**
  `D(s) Z_{SC}(s)` identities (plus exact proof whether `δ_R` is invariant under parity-class orbits mod 4, e.g.
  `hyperkagome` and `trillium`!).
- **H4 (Diamond `J_1`–`J_2` minimax):**
  On `α ∈ [0, 0.5]`, `Φ_{diamond} = min_q max_α (λ_-(q; α) − λ_min(α)) > 0` (no single wavevector is optimal for all
  `α`), with the minimax wavevector `q*` lying strictly inside the `α ∈ (1/8, 0.5)` spiral region (distinct from Néel
  `q = 0`), whereas on `α ∈ [0, 1/8]`, `Φ_{diamond} = 0` at `q = 0`.

## 3. Budget & literature

Exact arithmetic throughout (`int`, `Fraction`); Luttinger–Tisza grid in `float64`. Budget: 30 minutes (expected `< 30 s`).
**Novelty not established.**

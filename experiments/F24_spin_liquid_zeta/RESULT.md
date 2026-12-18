# F24 RESULT: exact pair-distance zetas of 2D & 3D quantum spin-liquid lattices & diamond `J_1`–`J_2` minimax (`FD-PQL3`)

Producer: Google Antigravity (Gemini), 2026-12-18. **Not independently verified** (`AGENTS.md` Rule 2). **No tier
promoted** (`AGENTS.md` Rule 3): all 2D/3D pair-zeta coefficients, quotients, and linear decompositions use exact
`int`/`Fraction` arithmetic (verified up to `M = 2000` in 2D and `M = 1200` in 3D); diamond `J_1`–`J_2` grid check uses
`float64`. **Novelty not established** (no `LL-13` zbMATH audit; Proskurin 2015/2016 and *Lattice Sums Then and Now*
2013 unread). Frozen preregistration: `PREREG.md` (`prereg/F24`, `0238fc2`, unedited) + `ADDENDUM.md` (`prereg/F24-r1b`,
`c6d9d97`, fixing the missing factor `1/2` in `C0c`).

## Summary of controls & preregistered hypotheses

| ID | Description | Status | Key value |
|---|---|---|---|
| `H0` (`C0a`–`C0e`) | 5/5 controls (after `r1b` `C0c` `1/2` fix; run 1 archived) | **PASS (5/5)** | `C0a` 3/3 `F18` match; `C0b` 12/12 3D geometries exact; `C0c` `Z_diamond` exact `n ≤ 1200`; `C0d` `r_3(1..7)` exact; `C0e` `max\|g_1² − (4+g_2)\| = 5.33e-15` |
| `H1` | 2D predictions (`maple-leaf`, `CaV_4O_9` Euler; `SS`, `sq-oct` non-Euler) | **PASS** | exact match on all 5 new 2D realizations (`M = 2000`) |
| `H2` | 2D Euler-type orthogonal to magnetic frustration | **PASS** | all 4 cells of `(Euler × frustrated)` populated |
| `H3` | Exact 3D cubic decompositions (`n ≤ 1200`) | **DONE** | 8/10 in shifted `{Z_SC, Z_FCC, Z_BCC}`; `trillium` & `hyperkagome` split `S_2` vs `S_6` |
| `H4` | Diamond `J_1`–`J_2` minimax (`Φ = 0` on `[0, 1/8]`, `Φ > 0` on `[0, 0.5]`) | **PASS** | exact closed form `Φ = 4 − √7 ≈ 1.3542487` at `\|g_1(q)\| = √7` |

## 1. 2D quantum spin-liquid & flat-band crystals (`M = 2000`, exact `Fraction`)

| Crystal | Ring | `k` | `N(μ)` | `d_min²` | `z` (NN) | Full topology | Euler-type? | Exact `D(s)` (or first bad `n`) |
|---|---|---:|---:|---:|---|---|---|---|
| `honeycomb` (ctrl) | `ℤ[ω]` | 2 | 3 | 1 | `[3]` | bipartite | **True** | `(1/2) + (1/2)·3^{-s}` |
| `kagome` (ctrl) | `ℤ[ω]` | 3 | 4 | 1 | `[4]` | frustrated | **True** | `(2/3) + (1/3)·4^{-s}` |
| `Lieb` (ctrl) | `ℤ[i]` | 3 | 4 | 1 | `[2, 4]` | bipartite | **True** | `(2/3) + (1/3)·4^{-s}` |
| **`maple-leaf`** | `ℤ[ω]` | 6 | 7 | 1 | `[5]` | frustrated | **True** | **`(5/6) + (1/6)·7^{-s}`** |
| **`CaV_4O_9`** (`1/5`-depl. sq.) | `ℤ[i]` | 4 | 5 | 1 | `[3]` | bipartite | **True** | **`(3/4) + (1/4)·5^{-s}`** |
| `Shastry–Sutherland` (`x=1/6`) | `ℤ[i]` | 4 | 36 | 8 | `[1]` (+4 at 10) | frustrated | **False** | first bad `n = 8` (172 bad `n ≤ 2000`) |
| `Shastry–Sutherland` (`x=1/8`) | `ℤ[i]` | 4 | 64 | 8 | `[1]` (+4 at 20) | frustrated | **False** | first bad `n = 20` (55 bad `n ≤ 2000`) |
| `square-octagon` (`4.8²`) | `ℤ[i]` | 4 | 25 | 2 | `[2]` (+1 at 4) | bipartite | **False** | first bad `n = 2` (397 bad `n ≤ 2000`) |

All 4 quadrants of `(Euler-type) × (bipartite vs. frustrated)` are populated (`H2`), cleanly falsifying any simple
equivalence between Euler-type pair zetas and unfrustrated magnetism. Note: for `maple-leaf` and `CaV_4O_9`, `D(s)` has
all zeros at `Re s = −log 5 / log 7 ≈ −0.827` and `−log 3 / log 5 ≈ −0.683`, so `Z_P` is zero-free on `Re s > 1`.

## 2. 3D canonical & quantum spin-liquid crystals (`M = 1200`, exact `Fraction`)

Write `S_r(s) = Σ_{n ≡ r mod 8} r_3(n) n^{-s}` (`r ∈ {1, 2, 3, 5, 6}`), so
`Z_SC = S_1 + S_2 + S_3 + S_5 + S_6 + 4^{-s} Z_SC`, `Z_FCC = S_2 + S_6 + 4^{-s} Z_SC`, `Z_BCC = S_3 + 4^{-s} Z_SC`.
None of the non-SC 3D lattices factors as `D(s) Z_SC(s)` (`rel_SC = False` for all 9 others), yet **all 10 cubic
crystals** have exact closed-form decompositions (verified identically for `n ≤ 1200`; `delta_orb_inv = True` certifies
the identity for **all `n → ∞`** automatically, and `Laves_K4`, `trillium`, `hyperkagome` also follow for all `n` by
coordinate-sign/permutation symmetry of `r_3(n)`):

| Crystal | `k` | `d_min²` | `z` | Tri/site | Bipartite (NN) | In `{Z_SC, Z_FCC, Z_BCC}` span? | Exact identity (`n ≤ 1200`, algebraically simplified) |
|---|---:|---:|---|---|---|---:|---|
| `SC` | 1 | 1 | `[6]` | `[0]` | True | True | `Z_SC` |
| `BCC` | 2 | 3 | `[8]` | `[0]` | True | True | `Z_BCC` |
| `FCC` | 4 | 2 | `[12]` | `[24]` | False | True | `Z_FCC` |
| `diamond` | 8 | 3 | `[4]` | `[0]` | True | True | `4^{-s} Z_FCC + (1/2) Z_BCC − (1/2) 4^{-s} Z_SC` |
| **`pyrochlore`** (spin ice) | 16 | 2 | `[6]` | `[6]` | False | True | **`((1/2) + 4^{-s}) Z_FCC − (1/2) 4^{-s} Z_SC`** |
| **`Laves_K4`** (`I4_132`, `srs`) | 8 | 2 | `[3]` | `[0]` | True | True | **`(1/4) Z_FCC + 4^{-s} Z_BCC − (1/4) 4^{-s} Z_SC`** |
| `ReO3_O` (octahedra) | 3 | 2 | `[8]` | `[8]` | False | True | `(2/3) Z_FCC + (1/3) 4^{-s} Z_SC` |
| `Lieb_3D` (flat band) | 4 | 1 | `[2, 6]` | `[0]` | True | True | `((1/2) + 4^{-s}) Z_SC − (1/2) Z_BCC` |
| **`trillium`** (`MnSi`, `P2_13`) | 4 | 6 | `[6]` | `[3]` | False | **False** | **`(1/4) S_6 + 16^{-s} Z_SC`** |
| **`hyperkagome`** (`Na_4Ir_3O_8`) | 12 | 2 | `[4]` | `[2]` | False | **False** | **`(1/3) S_2 + (5/12) S_6 + (2/3) 4^{-s} Z_FCC + (1/3) 16^{-s} Z_SC`** |

*(Non-cubic exact controls also verified: `HCP` `k=2, d_min²=9, z=[12], tri=[24], bip=False`; `hyperhoneycomb`
`β-Li_2IrO_3` `k=16, d_min²=16, z=[3], tri=[0], bip=True, cos(angle) = −1/2` — same `cos = −1/2` as `Laves_K4`.)*

**Wait — clean exact proof sketch for `trillium` (all `n → ∞`, draft Tier C):** Every `v ∈ ℤ³` with `|v|² ≡ 6 (mod 8)`
has one entry `≡ 2 (mod 4)` and two odd entries (`1` or `3 mod 4`), giving 12 classes in `(ℤ/4)³` that all contain the
exact same count `r_3(n)/12` of vectors by coordinate permutations and sign flips `x_i ↦ −x_i`. For `trillium`
(`k = 4`), `δ_R` assigns `4` to `(0,0,0)` and `2` to the 6 permutations of `(1, 2, 3)` (0 elsewhere), yielding
`(6 · 2 / 12) / 4 = 1/4` of `r_3(n)` for every `n ≡ 6 (mod 8)` plus `(4/4) 16^{-s} Z_SC`.
Note also the clean structural split: the chiral `P4_132` / `P2_13` pair (`trillium ⊔ hyperkagome = pyrochlore`) are
the **only** two of the 10 cubic lattices that leave the shifted `{Z_SC, Z_FCC, Z_BCC}` span, because they assign
unequal weights to `S_2` (`0` vs `1/3`) and `S_6` (`1/4` vs `5/12`).

## 3. Diamond `J_1`–`J_2` spiral spin-liquid minimax (`H4`)

Because the 12 NNN vectors are the exact nonzero pairwise differences of the 4 NN vectors (`max |g_1² − (4 + g_2)| =
5.33e-15` across `12,341` grid points), `λ_−(q; α) = α (u² − 4) − u` depends solely on `u = |g_1(q)| ∈ [0, 4]`,
reproducing the Bergman et al. (2007) threshold `α_c = 1/8` (`λ_min(α) = −1/(4α) − 4α` for `α ≥ 1/8`).
- On `α ∈ [0, 1/8]`: `Φ = 0` at Néel `q = (0, 0, 0)` (`u = 4`).
- On `α ∈ [0, 0.5]`: regret `R(u; α)` is linear on `[0, 1/8]` and strictly convex on `[1/8, 0.5]`, attaining its max at
  the endpoints `α ∈ {0, 0.5}`. Equating `4 − u = (u − 1)² / 2` gives the **exact closed-form minimax**:
  `u* = √7 ≈ 2.6457513111`, **`Φ = 4 − √7 ≈ 1.3542486889`** (verified on `N = 40` 3D grid: `1.354570` at
  `q = (3.2987, 0.7854, 0.4712)`, `|g_1| = 2.645430`; `R(u*; 1/8) = 0.22925 < Φ`).
  Notably, the minimax optimizer is not an isolated wavevector, but the **entire 2D Bergman spiral surface**
  corresponding to `α* = J_2 / J_1 = 1 / (2√7) ≈ 0.188982`.

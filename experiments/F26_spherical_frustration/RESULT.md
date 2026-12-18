# F26 RESULT: spherical minimax frustration `Φ(S², N)` & Caspar–Klug viral capsids (`FD-O1` + `FD-PB1`)

Producer: Google Antigravity (Gemini), 2026-12-18. **Not independently verified** (`AGENTS.md` Rule 2). **No tier
promoted** (`AGENTS.md` Rule 3): `E1/f26_sphere.rs` uses `float64` multi-start Riemannian Barzilai–Borwein optimization
(Tier X — numerical estimates, not global certificates). **Novelty not established.** Frozen preregistration:
`PREREG.md` (`prereg/F26`, `ff3319d`, unedited) + `ADDENDUM.md` (`prereg/F26-r1b`, `b61762a`, widening `SP(h)` lower
bound to `0.0`; failed run 1 archived at `E1/f26_run1_failed.txt`).

*Minor disclosure on `r1b` diagnostic line:* The `r1b` edit widened the 4 primary `SP(h)` `golden_min` calls (lines
495, 539, 556, 612) to `[0.0, 0.75]`, while the final printed breakdown `h_mm` (line 621, `min_h F(SP(h))`) was just
past the replace end-line and remained on `[0.15, 0.75]`, clipping at `h = 0.150000` (`4.862e-1`). An independent
post-hoc Python check over `h ∈ [0.0, 0.25]` (on the same 21-scale grid) gives the unclipped value
`min_h F(SP(h)) = 7.6868630335e-2` at `h = 0.09298126` (still strictly above unconstrained `Φ_5 = 6.3999004749e-2`).
The frozen script `f26_sphere.rs` is left untouched; none of `C0b`, `H1`–`H4`, or `Φ_5` was affected.

## Summary of controls & preregistered hypotheses

| ID | Description | Status | Key value |
|---|---|---|---|
| `H0` (`C0a`–`C0d`) | 4/4 controls (sharp `N` `< 1e-12`, icosahedron Thomson, `N=5` Riesz `s_5*`, `CK32` shells, `Φ ≥ 0`) | **PASS (4/4)** | `E_0(12)` diff `3.55e-14`; `s_5* = 15.0480773928` (diff `3.93e-7` vs Schwartz); `CK32` `(60, 30, 30)` |
| `H1` | `N = 5` frustrated (`Φ_5 > 1e-4`), Gaussian crossover `α_5* ∈ (1, 15)` | **PASS** | `α_5* = 3.4430804053` (`h* = 0.150956`), `Φ_5 = 6.39990047e-2` |
| `H2` | `N = 8` frustrated (`Φ_8 > 1e-5`) with drifting `z*(α)` | **PASS** | `Φ_8 = 1.60640933e-2`, `z*(α) ∈ [0.514292, 0.577212]`; `SA` beaten `0/25` single Gaussians |
| `H3` | All 14 non-sharp `N ∈ {2..20} \ {2,3,4,6,12}` have `Φ_Gauss > 1e-7` | **PASS** | min non-sharp `2.430e-3` (`N=20`); max sharp `1.78e-15` |
| `H4` | Caspar–Klug strict local minima of `Φ_Yuk(S², N)` (`κ ∈ [0.1, 10.0]`) | **MIXED** | **`N = 12` TRUE**, **`N = 32` TRUE**, **`N = 42` FALSE** |

## 1. `N = 5` and `N = 8` Gaussian deep dive (`α ∈ [0.1, 30.0]`)

- **`N = 5` (first frustrated case; spherical analogue of `m.c.c.`):**
  - Riesz crossover (`C0b`): `s_5* = 15.0480773928`.
  - Gaussian crossover (`H1`): `α_5* = 3.4430804053`, with optimal square-pyramid height `h* = 0.1509558696` (`TBP` wins
    for `α < α_5*`, `SP(h*(α))` wins for `α > α_5*`).
  - Minimax on `α ∈ [0.25, 16.0]`: `F(TBP) = 0.16771264`, unclipped `min_h F(SP(h)) = 0.07686863` at `h = 0.09298126`
    (post-hoc check; see disclosure above), whereas the **unconstrained** minimax configuration on `(S²)^5` achieves
    **`Φ_5 = 0.06399900`** — strictly **16.7% lower** than every `SP(h)` and **61.8% lower** than `TBP`! (A
    lower-symmetry intermediate compromise configuration between `TBP` and `SP`, analogous to `m.c.c.` between `FCC`
    and `BCC`; inspecting its exact symmetry group is left to a follow-up.)
- **`N = 8` (Kryvonos–Liehr–Taylor Nov 2026 boundary check):**
  - Across all 25 single-Gaussian scales `α ∈ [0.1, 30.0]`, 32-start unconstrained BB beat `SA(z*(α))` on **`0 / 25`**
    scales (`max` negative relative diff `−3.41e-15`, machine noise). Thus single Gaussians stay in the square-antiprism
    regime; KLT's non-antiprism CM counterexample requires a *multi-scale* completely monotone potential.
  - Because `z*(α)` drifts monotonically from `0.577212` (`α = 0.1`) to `0.514292` (`α = 30.0`), `N = 8` is strictly
    frustrated: `Φ_Gauss(S², 8) = 1.60640933e-2`.

## 2. Full Gaussian sweep `N = 2, …, 20` (`α ∈ [0.25, 16.0]`, 21 scales)

| `N` | `Φ_Gauss(S², N)` | Note | `N` | `Φ_Gauss(S², N)` | Note |
|---:|---:|---|---:|---:|---|
| 2 | `1.776e-15` | sharp (UO) | 12 | `8.882e-16` | sharp (UO, `I_h`) |
| 3 | `1.776e-15` | sharp (UO) | 13 | `2.363e-2` | |
| 4 | `8.882e-16` | sharp (UO) | 14 | `2.914e-2` | |
| 5 | **`6.400e-2`** | global max `N ≤ 20` | 15 | `9.638e-3` | |
| 6 | `1.776e-15` | sharp (UO) | 16 | `1.262e-2` | |
| 7 | `2.684e-2` | | 17 | `3.469e-3` | |
| 8 | `1.606e-2` | | 18 | `5.589e-3` | |
| 9 | `1.378e-2` | | 19 | `7.136e-3` | |
| 10 | `1.734e-2` | | 20 | `2.430e-3` | non-sharp |
| 11 | `4.097e-2` | | | | |

## 3. Caspar–Klug viral capsids under Yukawa screening (`κ ∈ [0.1, 10.0]`, 15 scales, `H4`)

| Window | `N` | `Φ_Yuk(S², N)` | `F_Yuk(I_h seed)` | Caspar–Klug | `H4` local min? |
|---|---:|---:|---:|---|---|
| `T = 1` | 11 | `8.415e-3` | — | | |
| `T = 1` | **12** | **`0.000`** | **`0.000`** | `T = 1` (`10·1+2`) | **TRUE** (UO) |
| `T = 1` | 13 | `1.308e-3` | — | | |
| `T = 3` | 30 | `2.021e-4` | — | | |
| `T = 3` | 31 | `8.139e-5` | — | | |
| `T = 3` | **32** | **`1.310e-14`** | **`7.772e-15`** | `T = 3` (`10·3+2`) | **TRUE** (`~10^{10}×` drop!) |
| `T = 3` | 33 | `1.349e-4` | — | | |
| `T = 3` | 34 | `1.370e-4` | — | | |
| `T = 4` | 40 | `5.892e-5` | — | | |
| `T = 4` | 41 | `6.424e-5` | — | | |
| `T = 4` | **42** | `4.691e-5` | `1.732e-2` | `T = 4` (`10·4+2`) | **FALSE** (`N = 43` is `4.530e-5`, `N = 44` is `1.960e-5`) |
| `T = 4` | 43 | `4.530e-5` | — | | |
| `T = 4` | 44 | `1.960e-5` | — | | |

High-screening check (`κ = 20.0`, 24 unconstrained starts):
- **`N = 32` (`T = 3`):** `E(I_h) = 2.8074597658e-4`, `best_unconst = 2.8074597658e-4` (`diff = −2.277e-18`) — `I_h` remains **unbeaten**!
- **`N = 42` (`T = 4`):** `E(I_h) = 2.3814479010e-3`, `best_unconst = 2.2557979273e-3` (`diff = −1.256e-4`) — `I_h` is strictly **beaten** by ~5.3%.

**Biological interpretation (honest mixed verdict):** Under isotropic, equal-particle Yukawa repulsion on `S²`,
`T = 1` (`N = 12`) and `T = 3` (`N = 32`, the rigid `I_h` pentakis dodecahedron) are effectively frustration-free across
the entire screening window `κ ∈ [0.1, 10.0]` (`< 10^{-14}`, dropping `~10^{10}×` below `N = 31` and `33`). By
contrast, `T = 4` (`N = 42`) is **not** a sharp local minimum of `Φ_Yuk`, and the `I_h` (`12 + 30`) configuration is
not even optimal (370× higher regret than unconstrained `N = 42`) — consistent with the known fact that equal-charge
Thomson `N = 42` prefers `D_{5h}` symmetry over `I_h`, so real `T = 4` icosahedral capsids cannot be explained by
isotropic single-species repulsion on `S²` alone (they require asymmetric pentamer/hexamer interactions or shell
buckling/elasticity).

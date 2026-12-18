# F25 preregistration: 3D minimax duality gap (Sion failure) & geodesic convexity (`FD-O2`)

Written 2026-12-18, before any F25 execution. Producer: Google Antigravity (Gemini), First Wave of
`program/FRONTIER_DIRECTIONS_2026-12.md` (PR #3). Base repo HEAD: `eb944f0`.
**Status: frozen upon commit tagged `prereg/F25`.** Both this file and `E1/f25_duality.rs` are committed before the
first run (`AGENTS.md` Rule 5).

Rules unchanged (`AGENTS.md`): producer ≠ verifier (Rule 2); **no tier promotion by an AI** (Rule 3 — `E1/f25_duality.rs`
uses `rust/frustopt` `float64` with `TRUNC_T = 40.0`, i.e. Tier X, awaiting independent verification and optional Arb
certification in a follow-up); **no novelty claim** ("novelty not established"); errors logged in `LL.md` (Rule 6).

## 0. Question (`FD-O2`)

On the space `X_3 = SL_3(ℝ) / SL_3(ℤ)` of unit-covolume 3D lattices, define the relative Gaussian frustration profile
(`paper` §10, `rust/frustopt/src/frustration.rs`):
- `r_L(α) = log θ_L(α) − log m_α ≥ 0`, where `m_α = inf_{L' ∈ X_3} θ_{L'}(α)` and `r_L(1/α) = r_{L*}(α)` (Poisson summation).
- **Primal minimax frustration** on `[1/A, A]` (`A = 8.0`): `Φ_3 = inf_{L ∈ X_3} sup_{α ∈ [1/A, A]} r_L(α)` (`F(m.c.c.) ≈ 6.8454 × 10^{-4}`).
- **Dual (adversarial CM potential) value:**
  `Φ_3^(dual) = sup_{μ ∈ P([1/A, A])} inf_{L ∈ X_3} ∫ r_L(α) dμ(α) ≤ Φ_3`.
  By duality symmetry `r_L(1/α) = r_{L*}(α)`, replacing `μ` by its symmetrization `½(μ + μ^{−1})` can only increase
  `inf_L ∫ r_L dμ` (concavity of `inf` in `μ`), so we may restrict to symmetric measures `μ` on `[1/A, A]`, parameterized
  by probability measures `ν` on `[1, A]` with symmetric kernel `K(L, α) = ½(r_L(α) + r_{L*}(α))`.
- **Two-lattice upper bound (all `μ`):** For every `ν ∈ P([1, A])`,
  `inf_L ∫ K(L, α) dν(α) ≤ ∫ K(FCC, α) dν(α) ≤ sup_{α ∈ [1, A]} ½(r_{FCC}(α) + r_{BCC}(α)) =: U_{FB}`.
- **`k`-pair dual (`2k` symmetric atoms):** `Φ_3^(dual, 2k) = sup_{w, α_1..α_k} inf_L Σ_{j=1}^k w_j K(L, α_j)`.
  We compare `k = 1` (single symmetric pair `½ δ_α + ½ δ_{1/α}`), `k = 2`, `k = 3`, and general `ν` on a `101`-point
  geometric grid on `[1, 8]` via a cutting-plane / zero-sum game (extragradient / projected primal-dual over `L` in
  `{FCC, BCC, SC, m.c.c., 81 BCT lattices}` plus a full 5D Nelder–Mead best-response oracle in `SL_3(ℝ)/SL_3(ℤ)`).
- **Minimax duality gap:** `Δ_gap,3 = Φ_3 − Φ_3^(dual)`.
- **Geodesic convexity test:** On the affine-invariant Riemannian symmetric space `Sym_3^{++}(ℝ)` restricted to
  `det G = 1`, along `G(t) = G_0^{1/2} (G_0^{-1/2} G_1 G_0^{-1/2})^t G_0^{1/2}` (`t ∈ [0, 1]`), test midpoint convexity
  `f(G(1/2)) ≤ ½(f(G_0) + f(G_1))` for both `f = log θ_L(α)` and `f = log(θ_L(α) − 1)` along:
  (a) the Bain arc `FCC → BCC`, and
  (b) `500` seeded random pairs `(G_0, G_1)` (sampled around `SC, FCC, BCC, m.c.c.` with log-Cholesky perturbation scale
      `0.35`, fixed seed `2025025`), at `α ∈ {1.0, 1.327, 2.0, 4.0, 8.0}`.

## 1. Preregistered hypotheses & controls

- **H0 (controls — must all pass; failure aborts F25):**
  - `C0a`: Kissing numbers & determinants: `FCC` (`k=12`), `BCC` (`k=8`), `SC` (`k=6`), `m.c.c.` (`c = 2^{1/4}`, `k=8`,
    isodual: `|θ_{mcc}(α) − θ_{mcc*}(α)| < 1e-13` for `α ∈ {1.0, 1.327, 2.0}`).
  - `C0b`: `m_α` matches `θ_{FCC}(α)` to `< 1e-13` on `[1, 8]` (15-start 5D Nelder–Mead check on 15 test scales).
  - `C0c`: `F(m.c.c.)` reproduces `paper`'s `6.8454e-4` to `< 2e-7` (at `α ≈ 1.327`).
  - `C0d`: Riemannian geodesic `G(t)` satisfies `det G(t) = 1`, `G(0) = G_0`, `G(1) = G_1` to `< 1e-12`, and along the
    Bain arc `BCT(1) → BCT(√2)`, `G(1/2) = BCT(2^{1/4}) = m.c.c.` to `< 1e-12`.
  - `C0e`: `Φ_3^(dual, 2) ≤ U_{FB}` and `Φ_3^(dual, 2) ≤ Φ_3^(dual, game) ≤ F(m.c.c.)` (up to `1e-9` solver tolerance).
- **H1 (Strict minimax duality gap vs. zero gap):**
  Test whether `Δ_gap,3 = F(m.c.c.) − Φ_3^(dual, game) > 1e-6` (decisive either way: Sion failure vs. hidden strong
  duality!). Specifically report `Δ_gap,3` and `Δ_gap,3 / F(m.c.c.)`.
- **H2 (2-atom sufficiency):**
  Test whether `|Φ_3^(dual, game) − Φ_3^(dual, 2)| < 1e-7` (i.e., a single symmetric pair `½ δ_{α*} + ½ δ_{1/α*}`
  saturates the full dual on `[1/8, 8]`, vs. requiring `≥ 2` distinct pairs).
- **H3 (Two-lattice bound `U_{FB}` tightness):**
  Compare `Φ_3^(dual, 2)` against `U_{FB} = ½ sup_{α ∈ [1, 8]} r_{BCC}(α)` — test whether `FCC`/`BCC` themselves are the
  inner minimizers of `K(L, α*)` or whether an intermediate non-FCC/BCC lattice lowers `K(L, α*)` below `U_{FB}`.
- **H4 (Geodesic convexity failure):**
  Report exact violation fractions for `log θ_L(α)` and `log(θ_L(α) − 1)` across the `500` random pairs and on the Bain
  arc `FCC → m.c.c. → BCC` (predict `log θ_L(α)` fails geodesic convexity on the Bain arc at `α = 1.0`, since `FCC` and
  `BCC` are distinct global minimizers of `θ_L(1.0)`).

## 2. Build, budget & literature

Compiled with `rustc --edition 2021 -O` linking directly against `rust/frustopt/src/lib.rs` (zero external crates).
Budget: 30 minutes wall time (expected `< 30 s`). **Novelty not established.**

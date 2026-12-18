# F26 preregistration: spherical minimax frustration `Φ(S², N)` & Caspar–Klug viral capsids (`FD-O1` + `FD-PB1`)

Written 2026-12-18, before any F26 execution. Producer: Google Antigravity (Gemini), First Wave of
`program/FRONTIER_DIRECTIONS_2026-12.md` (PR #3). Base repo HEAD: `eb944f0`.
**Status: frozen upon commit tagged `prereg/F26`.** Both this file and `E1/f26_sphere.rs` are committed before the
first run (`AGENTS.md` Rule 5).

Rules unchanged (`AGENTS.md`): producer ≠ verifier (Rule 2); **no tier promotion by an AI** (Rule 3 — `E1/f26_sphere.rs`
is `float64` multi-start Riemannian optimization, i.e. Tier X upper bounds on `m_α` and `Φ`, awaiting independent
verification); **no novelty claim** ("novelty not established"); errors logged in `LL.md` (Rule 6); strict
anti-numerology (Rule 7). Note: `m_α(N)` found by multi-start optimization is an *upper* bound on the true global
minimum (hence `Φ` is estimated numerically, not certified globally).

## 0. Question (`FD-O1` + `FD-PB1`)

For a configuration `X = {x_1, …, x_N} ⊂ S²` (`‖x_i‖ = 1`) and a pairwise potential family `f_λ(r)` (`r = ‖x_i − x_j‖`):
- `E_λ(X) = Σ_{1 ≤ i < j ≤ N} f_λ(‖x_i − x_j‖)`
- `m_λ(N) = inf_{|X|=N} E_λ(X)`
- `r_X(λ) = log E_λ(X) − log m_λ(N) ≥ 0` (matching the repo's `frustopt` log-ratio convention)
- `Φ(S², N; Λ) = inf_{|X|=N} sup_{λ ∈ Λ} r_X(λ)`.

Three sub-studies:
1. **`N = 5` & `N = 8` exact-symmetry analysis (`FD-O1`):**
   - **`N = 5`:** Compare the rigid triangular bipyramid (`TBP`) vs the 1-parameter square pyramid `SP(h)` (`h ∈ (0, 1)`)
     on:
     (a) Riesz `s`-energy `r^{−s}` to locate the crossover `s_5*` (control vs. Schwartz's `15.048077...`, cited in
         Kryvonos–Liehr–Taylor `arXiv:2609.22077`), and
     (b) Gaussian `e^{−α r²}` (`α ∈ [0.1, 30.0]`) to locate the crossover `α_5*` and the exact minimax `Φ_Gauss(S², 5)`
         (both over `{TBP, SP(h)}` and unconstrained `(S²)^5`).
   - **`N = 8`:** Compare the 1-parameter square antiprism `SA(z)` (`z ∈ (0, 1)`, 4 points at `+z`, 4 at `−z` rotated
     `45°`) vs `32`-start unconstrained Riemannian BB optimization on `(S²)^8` for Gaussian `α ∈ [0.1, 30.0]` (`25`
     scales), tracking `z*(α)`, checking whether any unconstrained configuration beats `SA(z*(α))` at any single `α`,
     and computing the minimax `Φ_Gauss(S², 8)`. (Context: Kryvonos–Liehr–Taylor 2026 proved `SA` uniquely minimizes all
     Riesz `s > −2` energies, yet constructed CM potentials where no `SA` is globally optimal.)
2. **Full Gaussian sweep `N = 2, …, 20` (`FD-O1`):**
   On `α ∈ [0.25, 16.0]` (`21` log-spaced scales), find `m_α(N)` via multi-start Riemannian Barzilai–Borwein (`BB`)
   gradient descent on `(S²)^N` (`24` seeded starts + exact symmetry seeds for `N ∈ {2,3,4,5,6,7,8,9,10,12,20}` +
   warm-starting the cross-scale candidate pool), then estimate `Φ_Gauss(S², N)` via:
   (a) best candidate from the union of scale minimizers, and
   (b) smoothed minimax (log-sum-exp `β_LSE = 200 → 2000 → 20000`) Riemannian optimization from the top 6 candidates + 6
       random starts.
3. **Caspar–Klug viral capsids under Yukawa screening (`FD-PB1`):**
   For `N ∈ {11, 12, 13, 30, 31, 32, 33, 34, 40, 41, 42, 43, 44}` (local windows around the first three Caspar–Klug
   magic numbers `T = 1 → N = 12`, `T = 3 → N = 32`, `T = 4 → N = 42`, where `T = h² + hk + k²` are `A_2` squared norms
   and `N = 10T + 2`), evaluate the Yukawa / screened-Coulomb potential `V_κ(r) = e^{−κ r} / r` across `κ ∈ [0.1, 10.0]`
   (`15` log-spaced values, modeling varying electrostatic screening length `κ^{−1}`).
   Include exact `I_h` Caspar–Klug seeds at `N = 12` (icosahedron), `N = 32` (12 vertices + 20 face centers), and
   `N = 42` (12 vertices + 30 edge midpoints), alongside `28` seeded Fibonacci-perturbed / random starts per `N`.
   Also run the same `N = 32, 42` check up to `κ = 20.0` (single-scale energy comparison) to test whether `I_h` stays
   globally optimal across the entire screening window.

## 1. Preregistered hypotheses & controls

- **H0 (controls — must all pass; failure aborts F26):**
  - `C0a`: Universal-optimality sharp configurations `N ∈ {2, 3, 4, 6, 12}` satisfy `Φ_Gauss(S², N) < 1e-12` (Cohn–Kumar
    2007), and `N = 12` Thomson (`κ = 0`) matches the exact analytic icosahedron energy `30/d_1 + 30/d_2 + 3` to `< 1e-12`.
  - `C0b`: `N = 5` Riesz crossover `s_5*` between `TBP` and `min_h SP(h)` satisfies `|s_5* − 15.048077| < 1e-4`
    (matching Schwartz's proved transition constant).
  - `C0c`: `N = 32` and `N = 42` exact `I_h` seeds have exact unit norm (`|‖x_i‖ − 1| < 1e-14`) and exact expected
    pairwise-distance degeneracy (for `N = 32`: 12 vertices of degree 5, 20 vertices of degree 6).
  - `C0d`: All `N = 2..20` satisfy `Φ_Gauss(S², N) ≥ −1e-12` (minimax optimizer checked back against `m_α(N)`).
- **H1 (`N = 5` is the first frustrated Gaussian case):**
  `Φ_Gauss(S², 5) > 0` (specifically `> 1e-4`), with a finite crossover `α_5* ∈ (1, 15)` between `TBP` (small `α`) and
  `SP(h)` (large `α`).
- **H2 (`N = 8` is frustrated and its optimal `z*(α)` drifts):**
  `Φ_Gauss(S², 8) > 1e-5` because `z*(α)` shifts with `α`; also report explicitly whether ANY unconstrained `(S²)^8`
  minimum beats `SA(z*(α))` at any `α ∈ [0.1, 30.0]` (testing the Gaussian boundary of Kryvonos–Liehr–Taylor's CM result).
- **H3 (Sharp-configuration zero classification for `N ≤ 20`):**
  For every `N ∈ {2..20} \ {2, 3, 4, 6, 12}`, `Φ_Gauss(S², N) > 1e-7` (note: watch `N = 7` or `N = 10` — report actual
  values honestly!).
- **H4 (Caspar–Klug local minima of `Φ_Yuk(S², N)`):**
  Test `Φ_Yuk(N_CK) < min(Φ_Yuk(N_CK − 1), Φ_Yuk(N_CK + 1))` for each of `N_CK ∈ {12, 32, 42}` across `κ ∈ [0.1, 10.0]`
  (expected trivial `0` at `N = 12`; decisive test at `N = 32` and `N = 42`!).

## 2. Build, budget & literature

Standalone Rust (`rustc --edition 2021 -O`, zero external crates). Fixed PRNG seed `2025026`.
Budget: 30 minutes wall time (expected `< 2` minutes). **Novelty not established.**

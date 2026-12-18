# F22 preregistration: signed Mertens function `M_L(x)` of frustration & cancellation ratio (`FD-M1`)

Written 2026-12-18, before any F22 execution. Producer: Google Antigravity (Gemini), First Wave of
`program/FRONTIER_DIRECTIONS_2026-12.md` (PR #3). Base repo HEAD: `eb944f0`.
**Status: frozen upon commit tagged `prereg/F22`.** Both this file and `E1/f22_mertens.py` are committed before the
first run (`AGENTS.md` Rule 5).

Rules unchanged (`AGENTS.md`): producer ≠ verifier (Rule 2); **no tier promotion by an AI** (Rule 3); **no novelty
claim** prior to `LL-13` zbMATH audit ("novelty not established"); errors logged in `LL.md` (Rule 6); claims restricted
to the tested `x` range (`LL-17`).

## 0. Question (`FD-M1`)

`F15-M` studied the **unsigned** sum `S_L(x) = Σ_{λ ≤ x} |m_L(λ)|` of the generalized Dirichlet inverse `m_L` of
`Z_L(s)` and proved (draft `PROOF_B2.md`) `σ_a(1/Z_L) = max(d/2, d/2 + φ(L))` for ranks 8, 16, 24.

Define the **signed Mertens function** and **cancellation ratio**:
- `M_L(x) = Σ_{λ ≤ x} m_L(λ)`
- `S_L(x) = Σ_{λ ≤ x} |m_L(λ)|`
- `R_L(x) = |M_L(x)| / S_L(x) ∈ [0, 1]`
- `N_sign(x)` = count of strict sign changes of `M_L` across consecutive nonzero partial sums in `[1, x]`.

Normalization (exact match with `F15-M`):
- Rooted lattices (`E_8, A_1^24, A_2^12, A_3^8, D_24`): `1/Z_L(s) = a(1)^{-1} Σ_{n≥1} m_L(n) n^{-s}`,
  `M_int(n) = a(1)^{Ω(n)} m_L(n) ∈ ℤ`.
- Leech (`Λ_24`, `a(1) = 0, a(2) = 196560`): `2^s Z(s)/a(2) = 1 + Σ_{n≥3} (a(n)/a(2)) (n/2)^{-s}`,
  inverse `Σ_{λ ∈ S} m_L(λ) λ^{-s}` on `S = ⟨{2} ∪ {p/2 : p odd}⟩`, `M_int(λ) = a(2)^{D(λ)} m_L(λ) ∈ ℤ`.

## 1. Precision safeguard

To prevent catastrophic IEEE-754 float64 cancellation in `M_L(x)`, partial sums `M_L(x)` and `S_L(x)` are accumulated in:
- **Exact Python `int`** for `E_8` (where `m_{E_8}(n) ∈ ℤ` is multiplicative: `m(p) = −(1+p³)`, `m(p²) = p³`, `m(p^k) = 0`
  for `k ≥ 3`).
- **`python-flint` Arb ball arithmetic (`ctx.prec = 256` bits)** for `A_1^24, A_2^12, A_3^8, D_24`, and `Λ_24`, converting
  each exact integer ratio `M_int / a(n_0)^deg` via precomputed Arb inverse powers.

## 2. Scope & parameters

- Rooted lattices (`A_1^24, A_2^12, A_3^8, D_24`): `X = 200_000` (includes `100_000` exact cross-check against `F15-M`).
- `E_8`: exact recurrence to `X = 100_000` (cross-checked against multiplicative formula) + multiplicative formula to
  `X = 1_000_000` (in exact `int`, includes `100_000` and `1_000_000` cross-checks against `F15-M`).
- `Leech`: `X = 30_000` (includes `10_000` exact cross-check against `F15-M/data/b2_Leech_10000.json`).
- Checkpoints: 80 log-spaced checkpoints per decade (ensuring `Δ log x ≈ 0.029 ≪ 2π/23.33 ≈ 0.269`, i.e. `~9` samples
  per fundamental oscillation of the M3 Leech zero), plus exact powers of 10 in range.
- Explicit Perron comparison for Leech: using the 51 certified Leech zeros `ρ_j` from
  `experiments/F1_leech_zeros/certificate_1000.json` (centers refined to ~25 digits in 200-bit Arb), evaluate
  `M_{51}(x) = 2 Re Σ_{j=1}^{51} a(2) (x/2)^{ρ_j} / (ρ_j Z'(ρ_j))` (and also `M_1(x)` using only M3, `j = 1`)
  and compare `M_L(x) / S_L(x)` vs `M_{51}(x) / S_L(x)` on `x ∈ [100, 30000]`.
  (Note: `M_{51}` omits `Im ρ > 1000` and all poles with `Re ρ ≤ 12`.)
- Budget: 30 minutes wall time (expected ~2–5 minutes).

## 3. Preregistered hypotheses & controls

- **H0 (controls — must all pass; failure aborts F22):**
  - `C0a`: `E_8` multiplicative formula matches exact Dirichlet-inverse recurrence for all `1 ≤ n ≤ 100_000`.
  - `C0b`: `S_L(100_000)` matches committed `F15-M/data/b2_*_1000000.json` to relative error `< 1e-13` for all 5 rooted
    lattices; `S_{E_8}(1_000_000)` matches to `< 1e-13`; `S_{Leech}(10_000)` and element count (`97325`) match
    `F15-M/data/b2_Leech_10000.json` to `< 1e-13` (exact for count).
  - `C0c`: Direct `Fraction` convolution identity `(b * m)(λ) = δ_{λ, 1}` verified for `n ∈ {1..20, 360, 720}` (rooted)
    and all `λ ≤ 30` (Leech).
  - `C0d`: Relative Arb radius of `M_L(x)` is `< 1e-30` at every nonzero recorded checkpoint (no unresolved cancellation).
  - `C0e`: Analytic derivative `Z'(ρ_j)` matches central finite difference `(Z(ρ_j + h) − Z(ρ_j − h)) / (2h)` to `< 1e-15`
    for `j = 1` and `j = 46`.
- **H1 (`E_8` strong RH-consistent cancellation):**
  On `[10^3, 10^6]`, the running-envelope log-log slope of `max_{y ≤ x} |M_{E_8}(y)|` lies in `[3.3, 3.7]` (matching
  the RH heuristic `O(x^{3.5 + ε})` from `1/(ζ(s)ζ(s−3))`), and `R_{E_8}(x) < 0.01` at `x = 10^6`.
- **H2 (Leech sign oscillations):** `M_{Λ_24}(x)` has `N_sign(30_000) ≥ 10`.
- **H3 (51-zero Perron correlation on Leech):** Pearson correlation between `M_{Λ_24}(x)/S_{Λ_24}(x)` and
  `M_{51}(x)/S_{Λ_24}(x)` over log-spaced checkpoints in `[100, 30_000]` satisfies `r > 0.5`.
  (If `r ≤ 0.5`, H3 is cleanly refuted — e.g., indicating that higher zeros `Im ρ > 1000` with larger `Re ρ` already
  dominate or interfere strongly at `x ≤ 30_000`.)
- **H4 (Higher-`φ` cancellation ratio vs `E_8`):** Across checkpoints in `[10^4, 10^5]`,
  `max R_{A_1^24}(x) > max R_{E_8}(x)`.

## 4. Literature & novelty

Reuses `F15-M` (`mlib.py`, `b2_roots.py`, `b2_leech.py`) and `F1_leech_zeros/certificate_1000.json`. Standard Perron
formula for generalized Dirichlet series; **novelty not established.**

# F23 preregistration: open-system decoherence threshold `γ_c` & arithmetic QSL penalty on the 51 certified Leech zeros (`FD-PQ4`)

Written 2026-12-18, before any F23 execution. Producer: Google Antigravity (Gemini), First Wave of
`program/FRONTIER_DIRECTIONS_2026-12.md` (PR #3). Base repo HEAD: `eb944f0`.
**Status: frozen upon commit tagged `prereg/F23`.** Both this file and `E1/f23_open_quantum.py` are committed before
the first run (`AGENTS.md` Rule 5).

Rules unchanged (`AGENTS.md`): producer ≠ verifier (Rule 2); **no tier promotion by an AI** (Rule 3); **no novelty
claim** prior to `LL-13` zbMATH audit ("novelty not established"); errors logged in `LL.md` (Rule 6); outward rounding
on printed lower/upper bounds (`LL-16` D1). Note: per `FRONTIER_DIRECTIONS_2026-12.md` §0.2, the `H = Σ (log n) |n⟩⟨n|`
dictionary is an engineered simulator spectrum (Wei–Liu 2012; `paper` §12), not a claim about naturally occurring
Hamiltonians.

## 0. Question (`FD-PQ4`)

In the engineered Leech Loschmidt amplitude (`paper` §12, `F17`):
`A_β(t) = Z(β + i t) / Z(β)` (`β > 12`, `t ≥ 0`), where `Z(s) = Σ_{n≥2} a(n) n^{-s}`.

An open-system probe-bath channel multiplies the `n`-th mode by `e^{-γ_n t}`:
`A_β^(γ)(t) = [Σ_{n≥2} a(n) n^{-(β + it)} e^{-γ_n t}] / Z(β)`.

We study four concrete decay laws (plus finite truncation `n ≤ N`):
1. **Linear-in-energy** `γ_n = γ log n` (probe-controlled Lindblad `L = |1⟩⟨1| ⊗ √(2γ H)` on `H ≥ 0`, or non-Hermitian
   `H_eff = (1 − iγ) H`): exact tilted ray `A_β^(γ)(t) = Z(β + (γ + i) t) / Z(β)`.
   Exact zero hits `ρ_j = σ_j + i t_j` (`σ_j > 12, t_j > 0`) iff `β = σ_j − γ t_j > 12`, yielding the exact ceiling
   `γ < γ_c^(lin)(ρ_j) := (σ_j − 12) / t_j`.
2. **Quadratic pure dephasing** `γ_n = γ (log n)²` (`L = |1⟩⟨1| ⊗ √(2γ) H`, or standard pure dephasing): leaves the
   tilted-ray family.
3. **Level-independent probe decay** `γ_n = γ`: `|A_β^(γ)(t)|² = e^{-2γt} |A_β^(0)(t)|²` (zero location unchanged;
   echo envelope decays by `e^{-2γt}`).
4. **Power-law decay** `γ_n = γ n^{1/2}` (evaluated on truncated series `N = 300`).

We also evaluate the **arithmetic quantum speed-limit (QSL) penalty** at all 51 certified Leech zeros `ρ_j` from
`experiments/F1_leech_zeros/certificate_1000.json`:
- `⟨H − E_0⟩_β = −Z'(β)/Z(β) − log 2` (ground state `E_0 = log 2`, since `a(1) = 0`)
- `t_ML(β) = π / (2 ⟨H − E_0⟩_β)` (Margolus–Levitin)
- `t_MT(β) = π / (2 ΔE(β))` with `ΔE(β)² = Z''(β)/Z(β) − (Z'(β)/Z(β))²` (Mandelstam–Tamm)
- `η_ML(j) = t_j / t_ML(σ_j)`, `η_MT(j) = t_j / t_MT(σ_j)`, `η_QSL(j) = t_j / max(t_ML(σ_j), t_MT(σ_j))`.

Finally, we compute the **exact `(N, γ)` trade-off** (truncation vs. decoherence) across:
- All 51 certified zeros: `γ_c^(lin)(j)` (Arb enclosure from `certificate_1000.json` boxes + refined 150-bit centers),
  `N_min(j)` (minimum `N` from `{20, 50, 100, 300, 1000, 3000}` such that the unperturbed truncated Loschmidt echo
  `min_{t ∈ [t_j − 0.2, t_j + 0.2]} |A_{σ_j, N}^(0)(t)|² < 10^{-4}`), and the Pareto-undominated zeros maximizing
  `γ_c^(lin)` and minimizing `N_min`.
- Three flagship zeros (`j = 1` M3 at `12.384 + 23.330 i`, `j = 2` at `12.350 + 38.415 i`, `j = 46` rightmost at
  `12.696 + 875.011 i`): minimum `|A_{β, N}^(γ)(t)|²` near `t_j` (with `N = 1000` for `j = 1, 2` and `N = 300` for `j = 46`,
  and exact `Z` for `γ_n = γ log n`) across `γ` grids, bisecting the `10^{-4}` echo-visibility threshold `γ_{10^-4}` for
  both fixed `β = σ_j` and detuned `β = σ_j − γ t_j` (linear) / `β = σ_j − 2 γ (log 2) t_j` (quadratic, keeping `β ≥ 12.01`).

## 1. Preregistered hypotheses & controls

- **H0 (controls — must all pass; failure aborts F23):**
  - `C0a`: At `β = 12.3840149464501` (`F17` M3 zero), `⟨H⟩_β` matches `F17/output.txt` (`3.0346501`) to `< 1e-6`, and
    `t_ML` matches `0.670850` to `< 1e-6`.
  - `C0b`: At `j = 1` (`β = σ_1 − γ t_1` with `γ = 0.005 < γ_c^(lin)`), the exact tilted-ray amplitude
    `A_β^(γ)(t_1) = Z(β + (γ + i) t_1) / Z(β)` satisfies `|A| < 10^{-20}` (exact zero survival verified in Arb).
  - `C0c`: `ΔE(β)² > 0` for all 51 zeros, and `Z''(β)` matches central finite difference at `β = 12.5` to `< 1e-18`.
  - `C0d`: All 51 certified boxes in `certificate_1000.json` have `re_lower = center_re − half_side > 12` (so every
    `γ_c^(lin)` Arb lower bound is strictly positive).
  - `C0e`: Level-independent decay identity `|A_{σ_1, 300}^(γ)(t)|² == e^{-2γt} |A_{σ_1, 300}^(0)(t)|²` holds to `< 1e-30`
    in Arb at `γ = 0.01, t = 10`.
- **H1 (First zero vs. rightmost zero resilience reversal):**
  `γ_c^(lin)(j = 1) / γ_c^(lin)(j = 46) > 15` (early zero `j = 1` tolerates `> 15×` stronger linear-in-energy decay),
  whereas `|A_{σ_1, 50}^(0)(t_1)|² > |A_{σ_46, 50}^(0)(t_46)|²` (late/rightmost zero `j = 46` suffers smaller truncation
  error at `N = 50`).
- **H2 (Global maximum of `γ_c^(lin)` among the 51 certified zeros):**
  `j = 1` (M3) achieves the strictly largest `γ_c^(lin)` among all 51 certified zeros (`t_j ≤ 1000`).
- **H3 (QSL penalty exceeds 30× everywhere in the 51 zeros):**
  `min_{1 ≤ j ≤ 51} η_QSL(j) > 30`.
- **H4 (Quadratic dephasing threshold tighter than linear-in-energy, and strictly rescued by `β`-detuning):**
  At `j = 1`, `γ_{10^-4}^(quad)(fixed β) < γ_c^(lin)(1)`, and `β`-detuning (`β = σ_1 − 2γ (log 2) t_1`) increases
  `γ_{10^-4}^(quad)` by `> 2×` compared to fixed `β = σ_1`.

## 2. Precision, parameters & budget

- `ctx.prec = 200` bits for Arb enclosures of `Z, Z', Z''` (`NTAU_FAST = 2000` for zero refinement and QSL derivatives, `NTAU = 10000` for the `C0b` `< 1e-20` tilted-ray zero-survival enclosure, Deligne tail `< 2 · 10000^{-5}/5 = 4e-21`).
- Exact integer `a(n)` (`n ≤ 3000`) computed from `mlib` (`65520/691 · (σ_11 − τ)`), asserted against `a(2)=196560, a(3)=16773120`.
- Truncation echo searches use fast 53-bit complex sums on a fine grid + golden-section/Brent refinement around `t_j`,
  followed by Arb verification of the reported `|A|²` at the refined `(β, t)`.
- Budget: 30 minutes wall time (expected `< 2` minutes).
- **Novelty not established.**

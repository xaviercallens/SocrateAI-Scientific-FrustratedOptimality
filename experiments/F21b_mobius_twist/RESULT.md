# F21 RESULT: classical Möbius twist `Z_L^(μ)` and squarefree `Z_L^(μ²)` on Leech and Niemeier lattices (`FD-M2`)

Producer: Google Antigravity (Gemini), 2026-12-18. **Not independently verified** (`AGENTS.md` Rule 2). **No tier
promoted** (`AGENTS.md` Rule 3): all outputs await independent replay/review and human tier verdict (target tier after
verification: B for Arb enclosures, C for algebraic/analytic lemmas L1–L7; `H5` candidate scan is float64, while every
reported zero box is an Arb 200-bit argument-principle enclosure). **Novelty not established** (no `LL-13` zbMATH
search performed). Frozen preregistration: `PREREG.md` (tag `prereg/F21`, commit `b90a075`, unedited).

All lower bounds below are rounded **outward downward** (`arb(s) <= x` asserted) and all upper bounds **outward
upward** (`arb(s) >= x` asserted), per `LL-16` D1.

## Note on a prose typo in frozen `PREREG.md` (code unaffected)
In `PREREG.md` §1 Lemma L6, the displayed formula for `A_μ(σ)` wrote `log((1 + 2049·2^{-σ})/(1 + 24·2^{-σ}))`; the
denominator sign should be minus: `1 − τ(2)(−2^{-σ}) = 1 − (−24)(−2^{-σ}) = 1 − 24·2^{-σ}`. The frozen code
`ghat_p(2, -24, -y)` computes `(1 - (1+2^11)*(-y)) / (1 - (-24)*(-y)) = (1 + 2049 y)/(1 - 24 y)` accurately. `PREREG.md`
is left untouched per freeze rules.

## Summary of preregistered controls & hypotheses

| ID | Description | Status | Key value |
|---|---|---|---|
| `H0` (`C0a`–`C0e`) | All 5 embedded controls (direct sums, L4 for `p ≤ 100`, `E_8`, negative Krawczyk, `H_μ ∈ (0,1)`) | **PASS (5/5)** | `C0a` diff `≤ 5.44e-16 < 2.13e-15` at `18+3i`; `C0b` 25 primes exact |
| `H1` | Leech `σ_μ* = σ_{μ²}*` bracket width `< 10^{-20}` and `\|σ_μ* − σ*\| < 0.01` | **PASS** | shift `−2.8937437778… × 10^{-5}` (width `≤ 1.151e-28`) |
| `H2` | Leech dominance abscissa drops by `> 0.05` vs untwisted `13.4110697` | **PASS** | `13.056206256996…` (drop `≈ 0.354863`, width `≤ 3.787e-30`) |
| `H3` | `A_1^24` (`h=2`) and `A_2^12` (`h=3`) rise above `F9-H1`, remain `< σ_low(Leech)` | **PASS** | `A_1^24`: `12.718856…` (`+0.149781`); `A_2^12`: `12.282646…` (`+0.088519`) |
| `H4` | Leech uniquely maximizes `φ^(μ) = φ^(μ²)` across all 24 Niemeier lattices | **PASS (23/23)** | all 23 other lattices have `σ_up < 12.719 < 12.926` |
| `H5` | `≥ 1` Arb-certified explicit zero each for `Z_{Λ_24}^(μ)` and `Z_{Λ_24}^(μ²)` in `Re s > 12`, `0 < t ≤ 100` | **PASS** | `7` certified for `μ`, `2` certified for `μ²` (non-exhaustive) |

## 1. Main quantitative findings (`h = 0, 2, 3`, two-sided Arb enclosures)

1. **Separating squarefree support from Möbius sign (Lemma L3, draft C):**
   Because `ĝ_p(−p^{-s})` equals the `μ²` Euler factor, `(z_p) ↦ (−z_p)` on `𝕋^∞` implies `σ_μ*(L) = σ_{μ²}*(L)` for
   every Niemeier lattice `L` (under the same Kronecker–Hurwitz reduction as `F8-A3` Theorem R). The Möbius sign alters
   individual zero locations `Im ρ`, not `sup Re ρ`.

2. **Refutation of the naive `FD-M2` qualitative expectation on Leech:**
   In `program/FRONTIER_DIRECTIONS_2026-12.md`, `FD-M2` predicted `σ_μ*` "should shift dramatically". In fact, because
   `d_{p,1} = c_{p,1}` and `d_{p,2} = c_{p,2}` identically (Lemma L4, first differing at `k = 3`), removing *every*
   non-squarefree shell (`n = 4, 8, 9, 12, 16, …`) moves Leech's `σ*` by only **`−2.8937 × 10^{-5}`**:
   - `σ_low^(μ)(Λ_24) = 12.92631276303559319757757935855854` (Krawczyk at `s_neg − 10^{-28}`, `r = 10^{-15}`)
   - `σ_up^(μ)(Λ_24)  = 12.92631276303559319757757935867369` (160 adaptive boxes + Lemma E `0.635812 < 2π` + Lemma P2 `B_μ ≥ 1.235e8 > 0` + tail to `∞` at `13.412`)
   - Width: `≤ 1.151 × 10^{-28}`
   - Shift vs untwisted `F8-A3`: `∈ [−0.0000289374377782457501367446, −0.0000289374377782457501367444]`.
   - Meanwhile, the **dominance abscissa** drops sharply:
     `σ_dom^(μ²)(Λ_24) ∈ [13.05620625699649838189554843091413, 13.05620625699649838189554843091793]` (width `≤ 3.787 × 10^{-30}`),
     shrinking the arithmetic gap `σ_dom − σ*` from `≈ 0.4847` (untwisted) to `≈ 0.1299` (squarefree, a `~73%` drop).
   - Sign check of the tiny Leech drop: `A_μ(σ*) − A_orig(σ*) ≈ +7.147 × 10^{-6}` (positive, from `d_{2,3} > c_{2,3}`),
     while `dh/dσ ≈ +0.2466 > 0` (`M` decays faster than `A`), so the root moves down by `≈ −7.136e-6 / 0.2466 ≈ −2.894e-5`.

3. **Real-axis attainment for `A_1^24` (`h = 2`) and `A_2^12` (`h = 3`) (Lemma L5, draft C):**
   Unlike untwisted `Z_L` (positive coefficients, no real zero), `Z_L^(μ)` for `h ∈ {2, 3}` attains `σ_μ*` at its
   **unique real zero** in `(12, ∞)` (where `H_μ(σ) = |c_h|`), shifting strictly *upward* relative to `F9-H1`:
   - `A_1^24` (`h = 2`): `[12.718855962416454471971690474817, 12.718855962416454471971690474848]` (width `≤ 3.004e-29`, rise `+0.149781` vs untwisted `12.569075`).
   - `A_2^12` (`h = 3`): `[12.282645627615230262722605891346, 12.282645627615230262722605893269]` (width `≤ 1.923e-27`, rise `+0.088519` vs untwisted `12.194127`).

## 2. Upper exclusion bounds for all remaining 21 Niemeier lattices (`h ≥ 4`, Lemma L7)

**Important:** The column `σ_up` below is an **upper bound only** (`S_μ(σ_up) < √((log c_h)² + π²)`), NOT a two-sided
bracket on `σ_μ*(h)`. Every lattice is strictly below `σ_low^(μ)(Λ_24) = 12.926312…` (`23/23` total with `h = 2, 3`).

| `h` | Root system(s) | `\|w_h\| = √((log c_h)² + π²)` | Certified `σ_up` (upper bound only) |
|---:|---|---:|---:|
| 4 | `A3^8` | 5.3948 | `12.0045786820` |
| 5 | `A4^6` | 3.4099 | `12.0338854449` |
| 6 | `A5^4 D4`, `D4^6` | 3.2094 | `12.0415884617` |
| 7 | `A6^4` | 3.1523 | `12.0440989156` |
| 8 | `A7^2 D5^2` | 3.1417 | `12.0445793836` |
| 9 | `A8^3` | 3.1512 | `12.0441486023` |
| 10 | `A9^2 D6`, `D6^4` | 3.1703 | `12.0432884499` |
| 12 | `A11 D7 E6`, `E6^4` | 3.2212 | `12.0410914417` |
| 13 | `A12^2` | 3.2491 | `12.0399355296` |
| 14 | `D8^3` | 3.2774 | `12.0387960299` |
| 16 | `A15 D9` | 3.3336 | `12.0366291752` |
| 18 | `A17 E7`, `D10 E7^2` | 3.3881 | `12.0346488044` |
| 22 | `D12^2` | 3.4896 | `12.0312424792` |
| 25 | `A24` | 3.5593 | `12.0291057107` |
| 30 | `D16 E8`, `E8^3` | 3.6643 | `12.0261606325` |
| 46 | `D24` | 3.9322 | `12.0199404794` |

## 3. Explicit Arb-certified zeros of `Z_{Λ_24}^(μ)` and `Z_{Λ_24}^(μ²)` (`0 < t ≤ 100`, non-exhaustive)

Every box below passed 200-bit Arb argument principle (`winding ∈ (0.5, 1.5)`, zero excluded on every boundary ball,
left edge strictly `> 12`; sorted by `Im s`). Full details in `E1/f21_results.json`.

### `Z_{Λ_24}^(μ)` (7 certified)
- `12.3839526897 + 23.3300363208 i` (`h = 2e-4`, `Re s > 12.38375268`) — twin of untwisted M3 (`12.384015 + 23.329960 i`)
- `12.3505307461 + 38.4149104594 i` (`h = 5e-3`, `Re s > 12.34553074`) — twin of untwisted #2 (`12.350433 + 38.414909 i`)
- `12.2225507921 + 52.4504302643 i` (`h = 5e-3`, `Re s > 12.21755079`)
- `12.0473310698 + 57.1133394147 i` (`h = 2e-4`, `Re s > 12.04713106`)
- `12.0156829380 + 71.6600397113 i` (`h = 2e-4`, `Re s > 12.01548293`)
- `12.4225755317 + 85.8564724396 i` (`h = 5e-3`, `Re s > 12.41757553`)
- `12.0592353145 + 98.7602842545 i` (`h = 2e-4`, `Re s > 12.05903531`)

### `Z_{Λ_24}^(μ²)` (2 certified)
- `12.6065631203 + 37.8988703741 i` (`h = 1e-3`, `Re s > 12.60556312`) — flipped Bohr-torus phase (`2^{-it} ≈ +1`), already `Re s > 12.605` at `t ≈ 37.9`
- `12.4483605420 + 71.6355828351 i` (`h = 2e-4`, `Re s > 12.44816054`)

## Limits & verification checklist for the independent verifier
- All enclosures depend on Deligne's bound `|τ(n)| ≤ d(n) n^{11/2}` [L], `d(n) ≤ 2√n`, and `F8-A3` Theorem R (Kronecker–Hurwitz).
- `H5` is a non-exhaustive illustration within `0 < t ≤ 100` (not a claim that `Z^(μ²)` has only 2 zeros there).
- Verifier should independently check L1–L7 (including the negative-control sign check in `krawczyk_test`), replay
  `E1/f21_mobius.py`, cross-check `Z^(μ)` at a point with `mpmath`, and plant at least one mutant (e.g. wrong `τ(2)` or `L2` sign).

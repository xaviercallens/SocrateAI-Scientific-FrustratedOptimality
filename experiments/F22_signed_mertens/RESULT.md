# F22 RESULT: signed Mertens function `M_L(x)` of frustration & cancellation ratio (`FD-M1`)

Producer: Google Antigravity (Gemini), 2026-12-18. **Not independently verified** (`AGENTS.md` Rule 2). **No tier
promoted** (`AGENTS.md` Rule 3): all `M_L(x)` and `S_L(x)` accumulations are exact `int` (`E_8`) or 256-bit Arb ball
arithmetic (rank-24, max relative radius `3.19e-71`), while slope fits and Perron correlations are float64 (target
tier after verification: B for exact/Arb checkpoint values, X/C for empirical slopes and Perron fits). **Novelty not
established** (no `LL-13` zbMATH audit). Frozen preregistration: `PREREG.md` (tag `prereg/F22`, commit `c5bc11e`,
unedited). Claims apply strictly to the tested ranges of `x` (`LL-17`).

*Minor docstring note:* `f22_mertens.py` line 455 docstring still mentions `150 bits` although `ctx.prec = 200` is used
immediately below (line 474); frozen script is left untouched.

## Summary of controls & preregistered hypotheses

| ID | Description | Status | Key value |
|---|---|---|---|
| `H0` (`C0a`–`C0e`) | 5/5 controls (`E_8` mult = rec to `10^5`; `F15-M` `S(x)` match `< 1e-13`; exact `Fraction` convolution; Arb rel rad `< 1e-30`; `Z'` FD check) | **PASS (5/5)** | max `F15-M` rel diff `3.22e-14`; max Arb rel rad `3.19e-71`; `Z'` FD err `≤ 1.55e-34` |
| `H1` | `E_8` envelope slope in `[3.3, 3.7]` on `[10^3, 10^6]` and `R(10^6) < 0.01` | **PASS** | `env_M_slope = 3.5022`, `R(10^6) = 1.5542 × 10^{-3}` |
| `H2` | Leech `N_sign(30_000) ≥ 10` | **PASS** | `1,320` strict sign changes |
| `H3` | Leech 51-zero Perron Pearson `r > 0.5` on `[100, 30_000]` | **PASS** | `r(M, M_51) = 0.9870` (`185/200` sign agreement); `r(M, M_1) = 0.8038` |
| `H4` | `max R_{A_1^24}(x) > max R_{E_8}(x)` on `[10^4, 10^5]` | **PASS** | `0.2541` vs `0.0162` |

## 1. Per-lattice summary

| Lattice | `X` | `a(n_0)` | Sign changes | `S` slope | `max \|M\|` env slope | `R` range on top decade | Final `R(X)` | Max Arb rel rad |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| `E_8` | `1,000,000` | 240 | `3,114` | `3.9999` (`[10^3,10^6]`) | `3.5022` (`[10^3,10^6]`) | max `1.62e-2` (`[10^4,10^5]`) | `1.554e-3` | `0` (exact `int`) |
| `Leech` | `30,000` | 196,560 | `1,320` | `12.9255` (`[10^2,3·10^4]`) | `12.5375` (`[10^2,3·10^4]`) | `[6.23e-5, 3.14e-2]` (`[3·10^3,3·10^4]`) | `9.865e-3` | `3.19e-71` |
| `A_1^24` | `200,000` | 48 | `130` | `12.5686` (`[10^3,2·10^5]`) | `12.3666` (`[10^3,2·10^5]`) | `[1.07e-2, 2.54e-1]` (`[10^4,10^5]`) | `1.037e-1` | `3.06e-72` |
| `A_2^12` | `200,000` | 72 | `386` | `12.1935` (`[10^3,2·10^5]`) | `11.8254` (`[10^3,2·10^5]`) | `[5.20e-4, 9.92e-2]` (`[10^4,10^5]`) | `9.591e-3` | `3.10e-72` |
| `A_3^8` | `200,000` | 96 | `1,831` | `11.9950` (`[10^3,2·10^5]`) | `11.4896` (`[10^3,2·10^5]`) | `[9.93e-5, 4.17e-2]` (`[10^4,10^5]`) | `2.597e-3` | `3.41e-72` |
| `D_24` | `200,000` | 1,104 | **`1`** | `11.9765` (`[10^3,2·10^5]`) | `11.9095` (`[10^3,2·10^5]`) | **`[7.15e-1, 8.43e-1]`** (`[10^4,10^5]`) | `6.771e-1` | `1.94e-73` |

Exact final `E_8` integers (`X = 1,000,000`):
- `M_{E_8}(10^6) = 254617581301887334837`
- `zeros_m = 168090` (exact match with `F15-M/data/b2_E8_1000000.json`).

Leech (`X = 30,000`): `319,838` semigroup elements generated; at `x = 10,000`, count `= 97,325` (exact match with `F15-M`)
and `S(10^4)` relative difference `1.19e-15`.

## 2. Explicit 51-zero Perron formula on Leech (`H3`)

Using the 51 Lean/Arb-certified zeros of `Z_{Λ_24}` with `Im ρ ≤ 1000` (from `F1_leech_zeros/certificate_1000.json`,
refined in 200-bit Arb; `C0e` derivative check `≤ 1.55e-34`), across 200 log-spaced checkpoints in `[100, 30_000]`:
- **`M_{51}(x) / S(x)` vs `M_{Λ_24}(x) / S(x)`:** Pearson **`r = 0.9870`**, sign agreement **`185 / 200` (92.5%)**.
- **`M_1(x) / S(x)` (M3 zero `12.384 + 23.330 i` alone):** Pearson **`r = 0.8038`**.
- The residual `1 − r ≈ 0.013` arises from the unsummed zeros with `Im ρ > 1000` (and poles with `Re ρ ≤ 12`).

## 3. Post-hoc observation on `D_24` (Tier C, NOT preregistered)

`D_24` exhibits **only 1 strict sign change** across all `1 ≤ n ≤ 200,000` (flipping negative at `n = 2` and staying
negative with `R ∈ [0.715, 0.843]`), whereas `A_3^8` (which has a smaller `φ ≈ 0.0029` vs `D_24`'s `0.0176`) shows
`1,831` sign changes (`R ∈ [9.93e-5, 0.0417]`).

**Algebraic explanation (post-hoc, Tier C, unverified):** For distinct primes `p ≠ q` and a rooted Niemeier lattice
with `a(n) = E σ_11(n) + (a(1) − E) τ(n)` (`E = 65520/691 ≈ 94.819`, `a(1) = 24 h`):
- `m(p) = −a(p) / a(1) < 0`.
- `m(pq) = (2 a(p) a(q) − a(1) a(pq)) / a(1)² ≈ E (2 E − a(1)) / a(1)² · (pq)^{11}` (for large `p, q`).
Thus semiprime coefficients `m(pq)` flip sign from **positive** to **negative** at `a(1) = 2 E ≈ 189.64` (i.e., `h ≥ 8`):
- `A_1^24` (`48`), `A_2^12` (`72`), `A_3^8` (`96`) all have `a(1) < 2 E` ⇒ `m(pq) > 0` opposes `m(p) < 0`.
- `D_24` (`1,104 ≫ 189.64`) has `m(pq) < 0` *reinforcing* `m(p) < 0`!
(Asymptotically, `M_{D_24}(x)` must still oscillate because `Z_{D_24}` has complex zeros at `Re ρ ≈ 12.0176 > 12`, but
its first reversal back to positive occurs beyond `x = 200,000`.) Testing this `h = 7` (`a(1) = 168`) vs `h = 8` (`a(1) = 192`)
transition requires a separate preregistration.

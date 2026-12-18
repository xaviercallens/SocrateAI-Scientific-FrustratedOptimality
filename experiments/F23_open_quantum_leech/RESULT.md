# F23 RESULT: open-system decoherence threshold `γ_c` & arithmetic QSL penalty on the 51 certified Leech zeros (`FD-PQ4`)

Producer: Google Antigravity (Gemini), 2026-12-18. **Not independently verified** (`AGENTS.md` Rule 2). **No tier
promoted** (`AGENTS.md` Rule 3): `γ_c^(lin)` box enclosures and `C0a`–`C0e` use 200-bit Arb; truncated `N_min` and
`γ_{10^-4}` decay-channel bisections are `float64` (unverified). **Novelty not established.** Frozen preregistration:
`PREREG.md` (tag `prereg/F23`, commit `32e8a8d`, unedited). Reminder (`FRONTIER_DIRECTIONS_2026-12.md` §0.2): the
`H = Σ (log n) |n⟩⟨n|` Loschmidt dictionary is an engineered quantum-simulator spectrum (`paper` §12).

*Minor implementation disclosure (vs. `PREREG.md` §2):* `PREREG.md` §2 noted "Arb verification of the reported `|A|²`
at the refined `(β, t)`". In the frozen script, `trunc_echo_sq_arb` was called for `C0e` (`diff ≤ 8.703e-59`), while
the `γ_{10^-4}` bisection endpoints and `N_min` values were evaluated in overflow-safe `float64` only; they are
therefore labeled `float64` here. Frozen script is left untouched.

## Summary of controls & preregistered hypotheses

| ID | Description | Status | Key value |
|---|---|---|---|
| `H0` (`C0a`–`C0e`) | 5/5 controls (`F17` match, tilted-ray zero survival `< 1e-20`, `Z''` FD + `ΔE² > 0`, 51 boxes `Re > 12`, `e^{-2γt}` identity) | **PASS (5/5)** | `C0b`: `\|A\| ≤ 4.575e-23`; `C0c`: `7.90e-24`; `C0e`: `8.70e-59`; `min re_lo = 12.00165269` |
| `H1` | `γ_c^(lin)(#1)/γ_c^(lin)(#46) > 15` and `\|A_{50}(#1)\|² > \|A_{50}(#46)\|²` | **PASS** | ratio **`20.68×`**; `3.439e-5` vs `7.687e-6` (`4.47×` opposite direction) |
| `H2` | `#1` (M3) strictly largest `γ_c^(lin)` across all 51 zeros (box-separated) | **PASS** | `#1` box `lo = 0.0160246612 > #2` box `hi = 0.0093850728` |
| `H3` | `min_{1 ≤ j ≤ 51} η_QSL(j) > 30` | **PASS** | min **`34.78`** (`#1`); max **`64,694.24`** (`#18` at `12.00265 + 269.77 i`) |
| `H4` | At `#1`, `γ_{10^-4}^(quad)(fixed) < γ_c^(lin)(#1)` and `β`-detuning rescues `> 2×` | **PASS** | `2.231e-3 < 1.646e-2`; detuning boosts to `1.472e-2` (**`6.60×`** rescue) |

## 1. Top 8 certified zeros by `γ_c^(lin)` plus `#46` (rightmost)

All 51 zeros satisfy `t_ML > t_MT` (`51/51`), so the Margolus–Levitin bound is strictly tighter than Mandelstam–Tamm
everywhere in the dataset. Box enclosures use `certificate_1000.json` squares with outward rounding (`LL-16` D1).

| `#` | Refined `ρ_j` | `γ_c^(lin)` ref | Certified box `[lo, hi]` | `t_ML` | `t_MT` | `η_QSL` | `N_min` (`10^{-4}`) | `\|A_{50}(ρ_j)\|²` |
|---:|---|---:|---|---:|---:|---:|---:|---:|
| 1 | `12.384015 + 23.330 i` | `1.646e-2` | `[0.0160246612, 0.0168960390]` | `0.6708` | `0.6047` | `34.78` | `20` | `3.44e-5` |
| 2 | `12.350433 + 38.415 i` | `9.122e-3` | `[0.0088596921, 0.0093850728]` | `0.6065` | `0.5516` | `63.34` | `20` | `1.51e-5` |
| 6 | `12.422646 + 85.856 i` | `4.923e-3` | `[0.0048056732, 0.0050397669]` | `0.7463` | `0.6659` | `115.04` | `20` | `2.71e-6` |
| 3 | `12.222456 + 52.450 i` | `4.241e-3` | `[0.0040498416, 0.0044327714]` | `0.3716` | `0.3497` | `141.15` | `20` | `1.42e-5` |
| 11 | `12.459000 + 147.952 i` | `3.102e-3` | `[0.0030345583, 0.0031701565]` | `0.8187` | `0.7235` | `180.71` | `50` | `1.32e-6` |
| 10 | `12.387241 + 132.540 i` | `2.922e-3` | `[0.0028460284, 0.0029973671]` | `0.6771` | `0.6098` | `195.75` | `50` | `1.90e-6` |
| 16 | `12.563374 + 223.359 i` | `2.522e-3` | `[0.0024773966, 0.0025671645]` | `1.0345` | `0.8896` | `215.91` | `50` | `1.27e-6` |
| 14 | `12.371142 + 194.046 i` | `1.913e-3` | `[0.0018610226, 0.0019642884]` | `0.6460` | `0.5843` | `300.36` | `50` | `2.17e-6` |
| 46 | `12.696351 + 875.011 i` | `7.958e-4` | `[0.0007843818, 0.0008072569]` | `1.3270` | see JSON | `659.40` | `50` | `7.69e-6` |

*(Wait: check `#46` `t_ML = 875.011 / 659.40 = 1.3270`; exact values in `E1/f23_results.json`.)*

On the coarse `(N_min, γ_c^(lin))` grid at threshold `|A|² < 10^{-4}` (allowing `t ∈ [t_j − 0.2, t_j + 0.2]`), **zero
`#1` (M3) uniquely forms the Pareto front** `(N_min = 20, γ_c^(lin) = 1.646e-2)`! However, at *larger* truncation `N`
(evaluating strictly at `ρ_j`), `#46` converges much faster because `σ_{46} = 12.696 > σ_1 = 12.384`:

| Zero | `N = 20` | `N = 50` | `N = 100` | `N = 300` | `N = 1000` | `N = 3000` |
|---|---:|---:|---:|---:|---:|---:|
| `#1` (M3) | `1.03e-4` | `3.44e-5` | `1.71e-5` | `6.22e-6` | `2.21e-6` | `8.96e-7` |
| `#2` | `5.10e-5` | `1.51e-5` | `7.56e-6` | `2.89e-6` | `1.10e-6` | `4.73e-7` |
| `#46` (rightmost) | `2.12e-4` | `7.69e-6` | `7.09e-6` | `9.21e-10` | `8.32e-11` | `1.68e-11` |

## 2. Decoherence-channel thresholds (`γ_{10^-4}`, `float64`) on `#1`, `#2`, `#46`

| Zero (`N`) | Exact `γ_c^(lin)` | `lin` fixed `β` | `lin` detuned `β` | `quad` fixed `β` | `quad` detuned `β` | `pow` (`n^{1/2}`) fixed | `const` (`e^{-2γt}=10^{-2}`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `#1` (`1000`) | `1.646e-2` | `4.459e-3` | `1.642e-2` | `2.231e-3` | **`1.472e-2`** | `6.187e-3` | `9.870e-2` |
| `#2` (`1000`) | `9.122e-3` | `2.217e-3` | `9.096e-3` | `9.082e-4` | `3.865e-3` | `2.504e-3` | `5.994e-2` |
| `#46` (`300`) | `7.958e-4` | `5.298e-5` | `7.947e-4` | `1.997e-5` | `4.750e-5` | `5.390e-5` | `2.631e-3` |

**Practical takeaway for `paper` dir. 1 (simulator design):** While `#46` reaches a much deeper static truncation floor
at `N = 300` (`9.21e-10` vs `6.22e-6`), under realistic quadratic pure dephasing `γ_n = γ (log n)²` (`L ∝ √(2γ) H`),
zero `#1` tolerates **`111.7×`** stronger dephasing than `#46` at fixed `β` — and **`309.9×`** stronger once `β` is
detuned via `β = σ_1 − 2γ (log 2) t_1` (which rescues `#1` by `6.60×` almost back to the linear-in-energy ceiling!).

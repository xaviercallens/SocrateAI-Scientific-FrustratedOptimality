# F25 RESULT: 3D minimax duality gap (Sion failure) & geodesic convexity (`FD-O2`)

Producer: Google Antigravity (Gemini), 2026-12-18. **Not independently verified** (`AGENTS.md` Rule 2). **No tier
promoted** (`AGENTS.md` Rule 3): `E1/f25_duality.rs` runs in `float64` via `rust/frustopt` (`TRUNC_T = 40.0`, i.e.
Tier X numerical evidence, no Arb certification yet). **Novelty not established.** Frozen preregistration: `PREREG.md`
(tag `prereg/F25`, commit `889c0b2`, unedited).

## Summary of controls & preregistered hypotheses

| ID | Description | Status | Key value |
|---|---|---|---|
| `H0` (`C0a`–`C0e`) | 5/5 controls (kissing/isodual, `FCC = m_α` on 15 scales, `F(m.c.c.)`, geodesic endpoint/midpoint, duality ordering) | **PASS (5/5)** | `C0b` max gap `3.25e-15`; `C0c` `F(m.c.c.) = 6.84556270e-4` at `α = 1.32502045`; `C0d` `max\|G(½) − m.c.c.\| = 2.22e-15` |
| `H1` | Minimax duality gap `Δ_gap,3 = F(m.c.c.) − Φ_3^(dual)` | **STRICTLY POSITIVE** | **`2.08972426e-4`** vs `U_FB` (**`30.53%`** of `F(m.c.c.)`; `30.58%` on the 101-pt grid) |
| `H2` | 2-atom sufficiency (`k = 1` symmetric pair vs full dual) | **SATURATED** | Grid `\|dual_game − best_2_val\| = 1.41e-8`; continuous `dual_2 = 4.75583843e-4 == U_FB` |
| `H3` | Two-lattice bound `U_FB = ½ F(FCC)` tightness | **EXACT** | 5D Nelder–Mead at `α* = 1.41054224` hits `4.7558384315e-4 == U_FB` (`FCC`/`BCC` win; `m.c.c.` is `6.6665e-4`) |
| `H4` | Geodesic convexity of `log θ_L` and `log(θ_L − 1)` on `Sym_3^{++}` | **FAILS EVERYWHERE** | `log θ`: `99–133 / 500` viols; `log(θ − 1)`: `137–194 / 500` viols; Bain arc strictly positive at all 5 `α` |

## 1. Exact structure of the 3D minimax duality gap

For **every** probability measure `μ` on `(0, ∞)` (even with infinitely many atoms):
`inf_L ∫ r_L(α) dμ(α) ≤ ½ ∫ (r_FCC(α) + r_BCC(α)) dμ(α) ≤ ½ sup_{α ≥ 1} r_BCC(α) = ½ F(FCC) =: U_FB`.

| Quantity | Value (`float64`) | Scale `α` | Comment |
|---|---:|---:|---|
| Primal `F(m.c.c.)` | `6.8455626962e-4` | `1.32502045` | Matches `paper` `6.8454e-4` (`C0c`) |
| Primal `F(FCC) = sup r_BCC` | `9.5116768629e-4` | `1.41054224` | Peak of `log θ_BCC − log θ_FCC` |
| Two-lattice upper bound `U_FB = ½ F(FCC)` | **`4.7558384315e-4`** | `1.41054224` | Upper bound over *all* `μ ∈ P((0, ∞))` |
| 2-atom dual `Φ_3^(dual, 2)` (5D NM at `α*`) | **`4.7558384315e-4`** | `1.41054224` | Matches `U_FB` to all 11 printed digits! |
| `K(m.c.c., α*)` (for comparison) | `6.6665065594e-4` | `1.41054224` | Strictly *worse* than `FCC`/`BCC` at `α*` |
| 101-grid zero-sum game (Round 1, 0 cuts) | `[4.75080e-4, 4.75394e-4]` | `1.395 / 1.424` | `5D_BR viol = 6.73e-11`; weight splits `0.4776` / `0.5028` across the two grid points straddling `1.41054` |
| Duality gap `F(m.c.c.) − U_FB` | **`2.0897242648e-4`** | — | **`30.53%`** of `F(m.c.c.)` |

**Interpretation & caveat (`LL-17`):**
- Physically / game-theoretically: Sion's minimax theorem fails dramatically because `SL_3(ℝ)/SL_3(ℤ)` is non-convex.
  A single lattice (`m.c.c.`) must pay `6.846e-4` worst-case regret, whereas a *mixed* (randomized) 50/50 choice of
  `FCC` and `BCC` holds worst-case expected regret to `4.756e-4` (30.5% lower) against *every* scale `α`. Conversely,
  Nature's single worst-case adversarial CM potential is just the 2-atom symmetric pair
  `μ* = ½(δ_{α*} + δ_{1/α*})` at `α* ≈ 1.41054224` — where `FCC` and `BCC` (not `m.c.c.`, consistent with
  `α* ≪ a_c = 10.7445`!) are the global minimizers.
- **Important certification caveat:** The existing `F8-A2` certified lower bound is `Φ_3 > 3 × 10^{-4}` (Tier B),
  while `Φ_3 = F(m.c.c.) ≈ 6.846 × 10^{-4}` is Tier X (`C7`). Thus `Δ_gap,3 > 0` is unconditional in `float64` (and
  follows via a 1-line Arb proof once `Φ_3` is certified strictly above `U_FB ≈ 4.756 × 10^{-4}`!).
- **Minor stdout note:** At `j = 17` and `α = 1.41`, `shortest` reported `kiss = 2` and `4` on the unreduced NM
  output Gram matrix because near-equal shortest vectors split beyond `frustopt`'s `1 + 1e-7` tie tolerance after NM,
  even though `K(L)` equals `K(FCC) = K(BCC)` to `1e-15` (and at `α* = 1.41054224`, `kiss = 12`).

## 2. Geodesic convexity test on `Sym_3^{++}(ℝ)` (`det G = 1`, `H4`)

Note that along the Bain arc `BCT(1) → BCT(√2)`, the affine-invariant Riemannian midpoint `G(1/2)` equals
`BCT(2^{1/4}) = m.c.c.` directly (`max |G(1/2) − m.c.c.| = 2.22e-15`, `C0d`). Across `500` seeded random pairs
(seed `2025025`, log-Cholesky perturbation `0.35` around `SC, FCC, BCC, m.c.c.`) and on the Bain arc:

| `α` | `log θ_L` rand viols (`/500`) | Max viol (`log θ_L`) | `log(θ_L − 1)` rand viols (`/500`) | Max viol (`log(θ_L − 1)`) | Bain `log θ` excess | Bain `log(θ − 1)` excess |
|---:|---:|---:|---:|---:|---:|---:|
| `1.000` | `133` (`26.6%`) | `1.522e-1` | `137` (`27.4%`) | `5.764e-1` | `+3.159e-4` | `+1.679e-3` |
| `1.327` | `131` (`26.2%`) | `1.441e-1` | `149` (`29.8%`) | `1.082e+0` | `+2.247e-4` | `+3.786e-3` |
| `2.000` | `119` (`23.8%`) | `7.031e-2` | `161` (`32.2%`) | `2.139e+0` | `+4.183e-5` | `+1.014e-2` |
| `4.000` | `111` (`22.2%`) | `6.345e-3` | `184` (`36.8%`) | `4.897e+0` | `+6.624e-8` | `+5.891e-2` |
| `8.000` | `99` (`19.8%`) | `3.420e-5` | `194` (`38.8%`) | `9.905e+0` | `+2.476e-14` | `+2.558e-1` |

**Conclusion:** Neither `log θ_L(α)` nor `log(θ_L(α) − 1)` is geodesically convex on `Sym_3^{++}(ℝ)` (`det = 1`);
in fact `log(θ_L(α) − 1)` violations grow monotonically in both frequency and amplitude with `α`. Global certification
cannot be replaced by naive Riemannian convexity alone.

# F35 — Jessen zero density of charged NaCl, frozen against F40's count (2026-12-20, tag `prereg/F35`)
Producer: Claude (Opus 5.5). Nothing set; a verifier other than the producer is owed.
**Object.** Z(s) = Σ' (−1)^{x+y+z} (x²+y²+z²)^(−s) = Σ_n a(n) n^(−s) with a(n) = (−1)^n r₃(n), the charged NaCl sum of F37/F40.
**Theory (tier L).** For a Dirichlet series absolutely convergent for σ > 3/2, the Bohr–Jessen theorem (Jessen 1933; Jessen–Tornehave 1945; Borchsenius–Jessen) gives, for 3/2 < σ₁ < σ₂,
N(σ₁, σ₂; T) = c·T + o(T), with c = (φ′(σ₂) − φ′(σ₁))/(2π) and φ(σ) = ∫_{T^∞} log|F_σ(θ)| dθ.
Here F_σ(θ) = Σ a(n) n^(−σ) e^{i Σ_p k_p(n) θ_p} is the Bohr lift, with n = Π p^{k_p(n)}. Jessen's function φ is convex, and φ′ exists wherever no zero accumulates on the line, which is assumed (and tested below).
**Method.** Monte Carlo over the torus with independent uniform θ_p for p ≤ N. Truncation at n ≤ N = 20000; the L²(torus) norm of the omitted part is (Σ_{n>N} r₃(n)² n^(−2σ))^(1/2), which is reported. φ′(σ) is estimated by the symmetric difference (φ(σ+h) − φ(σ−h))/(2h) with h = 0.01, using the same θ samples for all four σ values (σ₁ = 1.55, σ₂ = 2.30). K = 200,000 samples, in blocks of 2,000, seed 35. The standard error comes from the block means.
**Prediction rule (computed after this file is frozen, then frozen itself under `prereg/F35-pred` before F40 reports).** Let c be the estimate and L₄₀ = 5.0·T₂ = 45.3236 the height of the F40 window (σ ∈ [1.55, 2.30], 11.1·T₂ < t ≤ 16.1·T₂). The predicted F40 count is n̂ = c·L₄₀. **Success:** F40's certified total winding W satisfies |W − n̂| ≤ max(2, 3·σ_c·L₄₀), where σ_c is the standard error of c. **Refuted:** |W − n̂| above that. F40 inconclusive: F35 inconclusive.
**In-sample check (disclosed as such).** F37 certified 6 zeros for −0.1·T₂ ≤ t ≤ 11.1·T₂ (length 101.52). c·101.52 is reported next to 6; it is not the test.
**Controls (failure ⇒ NO VERDICT).**
- C1: truncation stability: c at N = 20000 and N = 50000 (K = 50,000, same seed) agree within 3 standard errors.
- C2: φ is convex in σ on the grid {1.55, 1.7, 1.9, 2.1, 2.3}.
- C3: far right, at σ = 6 the n = 1 term dominates and φ(6) lies within 1e-3 of log 6 (an exact consequence of Jensen's formula when |a(1)| > Σ_{n≥2}|a(n)|n^(−6)).
- C4, planted controls of the estimator, same code: f(s) = 1 + b·2^(−s) has all its zeros on σ₀ = log₂ b, with density log 2/(2π) = 0.110318 per unit t. With b = 2^1.9 (σ₀ inside the strip), the estimate must be within 3 standard errors of 0.110318. With b = 2^2.6 (outside), it must be within 3 standard errors of 0.
**Not claimed.** Nothing about where the zeros lie (beat alignment is F40's question), and nothing for σ < 1.55. o(T) is not quantified: a count off by more than the tolerance would show that the window is too short for the asymptotic, not that Jessen is wrong.

## Frozen prediction (2026-12-20, tag `prereg/F35-pred`, before F40 reported any winding)
Run `E1/jessen.py 200000 20000` (`E1/run_output.txt`, `E1/jessen_results.json`, 75 min on one core), every control passed:
- C1: c is 0.05301 ± 0.00145 at N = 20000 and 0.05292 ± 0.00155 at N = 50000 (K = 50,000).
- C2: φ is convex.
- C3: φ(6) − log 6 = −4e-6.
- C4: the planted case inside the strip gives 0.10984 ± 0.00047 (expected 0.110318), outside 0.00016 ± 0.00020.

**c = 0.051410 ± 0.000685 per unit t.**
- F40 prediction: n̂ = c·45.3236 = **2.33**, tolerance 2. **Success iff F40's certified total winding W ∈ {1, 2, 3, 4}.** W = 0 or W ≥ 5 refutes.
- In-sample check (not the test): c·101.52 = 5.22 against the 6 zeros certified by F37.

At the time of this freeze, F40's output contained only vertical boundary pieces (V0 … V8), and no winding had been computed.

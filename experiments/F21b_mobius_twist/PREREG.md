# F21 preregistration: classical Möbius twist `Z_L^(μ)` and squarefree `Z_L^(μ²)` on Leech and Niemeier lattices (`FD-M2`)

Written 2026-12-18, before any F21 execution. Producer: Google Antigravity (Gemini), continuing the Recommended First
Wave of `program/FRONTIER_DIRECTIONS_2026-12.md` (merged in PR #3, `9f81f8c`) after owner instruction "implement and
continue". Base repo HEAD: `eb944f0`.
**Status: frozen upon commit tagged `prereg/F21`.** Both this file and `E1/f21_mobius.py` are committed before the
first run (`AGENTS.md` Rule 5).

Rules unchanged (`AGENTS.md`): tiers A/B/L/C; producer ≠ verifier (Rule 2); **no tier promotion by an AI** (Rule 3 —
reachable tier after independent verification and human verdict is indicated only as a target); **no novelty claim**
(prior-art zbMATH + citation-trail audit per `LL-13` is NOT performed here — wording stays "novelty not established");
every error goes to `LL.md` (Rule 6); lower bounds printed via outward rounding/floor (Rule per `LL-16` D1); titles and
claims cover only the tested region (`LL-17`).

## 0. Question (`FD-M2`)

For each even unimodular lattice `L` of rank 24 (the 24 Niemeier lattices, 19 distinct theta series indexed by Coxeter
number `h ∈ {0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 16, 18, 22, 25, 30, 46}`, `h = 0` being Leech `Λ_24`), with
`a_L(n) = #{x ∈ L : |x|² = 2n}` and `Z_L(s) = Σ_{n≥1} a_L(n) n^{-s}`:

Define the **classical Möbius-twisted** and **unsigned squarefree** Dirichlet series (for `Re s > 12`):
- `Z_L^(μ)(s)  = Σ_{n≥1} μ(n) a_L(n) n^{-s}`
- `Z_L^(μ²)(s) = Σ_{n≥1} μ(n)² a_L(n) n^{-s}`

and the **Liouville-twisted** control:
- `Z_L^(λ)(s)  = Σ_{n≥1} λ(n) a_L(n) n^{-s}` (where `λ(n) = (-1)^{Ω(n)}`).

Note `Z_L(s) = E · (ζ(s)ζ(s−11) + c_h L(Δ, s))` with `E = 65520/691` and `c_h = 691 h / 2730 − 1` (matching `F9-H1/h1lib.py`).

Questions:
1. Separate the effect of **removing non-squarefree shells** (`1 → μ²`) from the effect of the **Möbius sign** (`μ² → μ`)
   on `σ*(L) = sup{Re ρ : Z_L(ρ) = 0, Re ρ > 12}`.
2. Certify narrow Arb brackets (width `< 10^{-20}`) for `σ_μ*(L) = σ_{μ²}*(L)` on Leech (`h = 0`), `A_1^24` (`h = 2`),
   and `A_2^12` (`h = 3`), and compare with the certified `F8-A3` / `F9-H1` values for untwisted `Z_L`.
3. Certify the squarefree dominance abscissa `σ_dom^(μ)(Λ_24) = σ_dom^(μ²)(Λ_24)` (unique solution of
   `2 a(2) 2^{-σ} = Z_{Λ_24}^(μ²)(σ)` in `(12, ∞)`) and compare with untwisted `13.4110697...` (`F2`/`F17`).
4. Certify at least one explicit zero of `Z_{Λ_24}^(μ)(s)` and at least one explicit zero of `Z_{Λ_24}^(μ²)(s)` in
   `Re s > 12` via Arb argument principle (comparing with `F1` M3 zero `12.384015 + 23.329960 i`).
5. Test whether Leech uniquely maximizes `φ^(μ)(L) = σ_μ*(L) − 12` among all 24 Niemeier lattices (as in `F9-H1` for `Z_L`).

## 1. Exact algebraic identities & analytic lemmas (draft Tier C, to be checked by verifier)

For `Re s > 12`, both `σ_11` and `τ` are multiplicative, and `|τ(p)| ≤ 2 p^{11/2} < 1 + p^{11} < p^{Re s}` (Deligne [L]).
Since `μ(n)` and `μ(n)²` are multiplicative and supported on squarefree `n`:

- **L1 (Euler products).** For `ε ∈ {−1, +1}` (`ε = −1` for `μ`, `ε = +1` for `μ²`):
  - `E^(ε)(s) := Σ_{n≥1} f_ε(n) σ_11(n) n^{-s} = Π_p (1 + ε(1 + p^{11}) p^{-s})`.
  - `L^(ε)(Δ, s) := Σ_{n≥1} f_ε(n) τ(n) n^{-s} = Π_p (1 + ε τ(p) p^{-s})`.
  - `Z_L^(ε)(s) = E · (E^(ε)(s) + c_h L^(ε)(Δ, s))`.
  Both `E^(ε)` and `L^(ε)` converge absolutely and are nonzero on `Re s > 12`.

- **L2 (Fast convergent correction for `E^(ε)`).**
  - `E^(μ)(s)  = [ζ(s)ζ(s−11)]^{-1} · Π_p (1 − p^{11−2s} / ((1 − p^{-s})(1 − p^{11−s})))`.
  - `E^(μ²)(s) = [ζ(s)ζ(s−11) / (ζ(2s)ζ(2s−22))] · Π_p (1 − p^{11−2s} / ((1 + p^{-s})(1 + p^{11−s})))`.
  Proof check: `(1 ± x)(1 ± p^{11} x) − p^{11} x² = 1 ± (1 + p^{11}) x`.
  Tail over `p > P` (`P ≥ 2`, `σ = Re s > 12`): each correction term satisfies `|u_p| ≤ C_P(σ) p^{11−2σ}` with
  `C_P(σ) = [(1 − (P+1)^{-σ})(1 − (P+1)^{11−σ})]^{-1}`, hence
  `Σ_{p>P} |log(1 − u_p)| ≤ (C_P(σ) / (1 − u_max)) · P^{12−2σ} / (2σ − 12)` where `u_max = C_P(σ)(P+1)^{11−2σ} < 1`.
  For `L^(ε)(Δ, s)`: truncated at `N`, `|tail| ≤ Σ_{n>N} 2 n^{6−σ} ≤ 2 N^{7−σ} / (σ − 7)` (Deligne + `d(n) ≤ 2√n`).

- **L3 (Bohr-torus sign invariance: Möbius sign leaves `σ*` unchanged).**
  Define `H_μ(s) := E^(μ)(s) / L^(μ)(Δ, s) = Π_p ĝ_p(p^{-s})` with `ĝ_p(x) = (1 − (1 + p^{11}) x) / (1 − τ(p) x)`.
  Then `E^(μ²)(s) / L^(μ²)(Δ, s) = Π_p ĝ_p(−p^{-s})`.
  The map `(z_p)_p ↦ (−z_p)_p` is a homeomorphism of `𝕋^∞`, so `H_{μ,σ}(𝕋^∞) = H_{μ²,σ}(𝕋^∞)` for every `σ > 12`.
  By the Bohr-torus / Kronecker–Hurwitz reduction (`F8-A3` Theorem R):
  1. `σ_μ*(L) = σ_{μ²}*(L)` for every Niemeier lattice `L` (and similarly `σ_λ*(L) = σ*(L)` since `λ` is completely multiplicative).
  2. Individual zero heights `Im ρ` DO change (the extremal phase flips between `z_p` and `−z_p`).

- **L4 (Taylor coefficient coincidence with untwisted `Z_L`).**
  For `|x| < (1 + p^{11})^{-1}`, `ℓ̂_p(x) := log ĝ_p(x) = −Σ_{k≥1} d_{p,k} x^k` with
  `d_{p,k} = ((1 + p^{11})^k − τ(p)^k) / k > 0` (by Deligne, `|τ(p)| ≤ 2 p^{11/2} < 1 + p^{11}`).
  Compare with untwisted `c_{p,k} = (1 + p^{11k} − α_p^k − β_p^k) / k` (`α_p + β_p = τ(p)`, `α_p β_p = p^{11}`):
  - `d_{p,1} = c_{p,1} = 1 + p^{11} − τ(p)`.
  - `d_{p,2} = c_{p,2} = (1 + 2 p^{11} + p^{22} − τ(p)²) / 2`.
  - `d_{p,3} − c_{p,3} = p^{11}(1 + p^{11} − τ(p)) > 0`.
  (First divergence is only at order `k = 3`, i.e., `p^{-3σ}`!)

- **L5 (Exact real-axis attainment for `h ∈ {2, 3}`).**
  For `h ∈ {2, 3}`, `c_h ∈ (−1, 0)`, so `Z_L^(μ)(s) = 0 ⇔ H_μ(s) = |c_h| ∈ (0, 1)`.
  Since `d_{p,k} > 0`, `Re Σ_p ℓ̂_p(p^{-σ} z_p) ≥ −S_μ(σ) := Σ_p ℓ̂_p(p^{-σ}) = log H_μ(σ)`, with equality at `z_p = +1`
  for all `p`. Since `S_μ(σ)` strictly decreases from `+∞` (`σ ↓ 12`) to `0` (`σ → ∞`), `σ_μ*(L) = σ_{μ²}*(L)` equals
  the **unique real root** of `log H_μ(σ) = log |c_h|` in `(12, ∞)` — which is an *actual real zero* of `Z_L^(μ)`
  (and is approached by complex zeros of `Z_L^(μ²)` along `p^{-it} → −1`, as `Z_L^(μ²)` has positive coefficients).

- **L6 (Leech `h = 0` upper/lower reduction).**
  Same as `F8-A3` Lemmas E and P2 applied to `ĝ_p` and `d_{2,k}`:
  - `A_μ(σ) := ℓ̂_2(−2^{-σ}) = log((1 + 2049·2^{-σ})/(1 + 24·2^{-σ})) > 0`.
  - `M_μ(σ) := Σ_{p≥3} m̂_p(σ) = −log(H_μ(σ) / ĝ_2(2^{-σ}))`, `h_μ(σ) := A_μ(σ) − M_μ(σ)`.
  - For `σ ≥ 12.8`, `B_μ(y) = d_{2,1} d_{2,2} − Σ_{j<k, k−j even ≥ 2} (k−j)² d_{2,j} d_{2,k} y^{j+k−3}` with tail
    bounded via `k d_{2,k} ≤ 2073^k`, `ρ = 2073 y < 1`. If `B_μ(2^{-12.8}) > 0` and `m̂_2(12.8) + M_μ(12.8) < 2π`,
    then `h_μ(σ) > 0` excludes zeros on `Re s = σ`.
  - Tail to `∞`: `2^σ (2 d_{2,1} y − m̂_2(y))` non-decreasing, `2^σ M_μ(σ)` non-increasing.
  - Lower bound: Krawczyk on `F(θ_2, θ_3) = ℓ̂_2(2^{-σ} e^{iθ_2}) + ℓ̂_3(3^{-σ} e^{iθ_3}) − M_{μ,5}(σ) = 0`.

- **L7 (`h ≥ 4` upper exclusion).**
  For `h ≥ 4`, `c_h > 0`, so `Z_L^(μ)(s) = 0 ⇔ H_μ(s) = −c_h`, requiring `Σ_p ℓ̂_p(p^{-σ} z_p) ∈ log c_h + iπ(2ℤ + 1)`,
  hence `S_μ(σ) ≥ √((log c_h)² + π²)`. Thus any `σ > 12` with `S_μ(σ) < √((log c_h)² + π²)` is zero-free.
  Note `h = 0, 2, 3` are the ONLY Niemeier Coxeter numbers with `c_h < 0`.

## 2. Preregistered hypotheses & falsification criteria

- **H0 (controls — must all pass; failure aborts F21):**
  - `C0a`: `Z_{Λ_24}^(μ)(14 + 3i)` and `Z_{Λ_24}^(μ²)(14 + 3i)` from L1/L2 match direct partial sum `Σ_{n≤500} f(n) a(n) n^{-s}` within the rigorous tail bound `2 · 65520/691 · (N^{13−σ}/(σ−13) + ...)` (actually `a(n) ≤ 65520/691 · (n σ_11?)` — use exact `σ_11(n) ≤ ζ(11) n^{11} ≤ 2 n^{11}` and `|τ(n)| ≤ 2 n^6`, so `|a(n)| ≤ 200 n^{11}` for `n ≥ 2`!).
  - `C0b`: `L4` exact integer/rational verification of `d_{p,1} = c_{p,1}`, `d_{p,2} = c_{p,2}`, and `d_{p,3} − c_{p,3} = p^{11}(1 + p^{11} − τ(p))` for all primes `p ≤ 100`.
  - `C0c`: `Z_{E_8}^(μ)(s) = 240 Π_p (1 − (1+p³) p^{-s})` matches direct sum at `s = 6 + 2i`, and all factor zeros satisfy `Re s ≤ log_2 9 < 4`.
  - `C0d`: Negative controls: Leech Krawczyk fails at `σ_up + 10^{-10}` and at `σ = 13.5`; `h_μ(12.8) < 0`; `E_8` direct sum has no mismatch.
  - `C0e`: `F21` `Z_{Λ_24}^(μ)` and `Z_{Λ_24}^(μ²)` satisfy `H_μ(σ) = E^(μ)(σ)/L^(μ)(σ) ∈ (0, 1)` on `[12.01, 14]`.
- **H1 (Leech squarefree shift is small — refutes the naive `FD-M2` wording "should shift dramatically"):**
  `σ_μ*(Λ_24) = σ_{μ²}*(Λ_24)` satisfies `|σ_μ*(Λ_24) − σ*(Λ_24)| < 0.01`, where `σ*(Λ_24) = 12.9263417...` (`F8-A3`),
  because `d_{p,1} = c_{p,1}` and `d_{p,2} = c_{p,2}` (`L4`).
  **Refuted if:** certified `|σ_μ*(Λ_24) − σ*(Λ_24)| ≥ 0.01` (or if Leech Krawczyk + exclusion fails to certify a bracket of width `< 10^{-20}`).
- **H2 (Leech dominance abscissa drops noticeably):**
  Because `a(4), a(8), a(9), ...` are removed, `σ_dom^(μ²)(Λ_24) < 13.411` by more than `0.05`.
- **H3 (`A_1^24` and `A_2^12` rise strictly above untwisted `F9-H1` via real zeros of `Z_L^(μ)`):**
  `σ_μ*(A_1^24) > 12.5690748` and `σ_μ*(A_2^12) > 12.1941268`, each certified to width `< 10^{-20}`, and both strictly below `σ_low^(μ)(Λ_24)`.
- **H4 (Leech uniquely maximizes `φ^(μ)` across all 24 Niemeier lattices):**
  For all 18 nonzero `h` values (23 lattices), certified `σ_up^(μ)(h) < σ_low^(μ)(Λ_24)`.
- **H5 (explicit certified zeros in `Re s > 12`):**
  Scan `12.01 ≤ σ ≤ 12.95`, `0 < t ≤ 100` (53-bit grid + Newton) for `Z_{Λ_24}^(μ)` and `Z_{Λ_24}^(μ²)`, and certify at least 1 zero of each in `Re s > 12` via Arb 200-bit argument principle (left edge `> 12`, winding in `(0.5, 1.5)`).

## 3. Parameters, metric, budget & outputs

- Precision: `ctx.prec = 256` bits (200 bits for zero certification).
- `NTAU = 100000` for `σ*` brackets (Deligne tail at `σ = 12.9` is `~1.1e-30`; at `σ = 12.2` is `~4.4e-27`), `P_CORR = 1000` for `E^(ε)` product correction (tail `< 10^{-37}`).
- `NTAU_ZERO = 2000`, `P_CORR_ZERO = 200` for explicit complex-zero certification (tails `< 10^{-16}`).
- Metric: `M_ctrl` (controls passed, target `5/5`), bracket widths for `h ∈ {0, 2, 3}` (target `< 10^{-20}`), count of Niemeier lattices certified `< σ_low^(μ)(Λ_24)` (target `23/23`), count of certified explicit zeros (`≥ 1` each for `μ` and `μ²`), and whether `H1`–`H5` hold or are refuted.
- Wall-time budget: 30 minutes (expected `< 2` minutes). If exceeded, stop and record coverage.
- Files produced: `E1/f21_mobius.py`, `E1/CMD.txt`, `E1/f21_output.txt`, `E1/f21_results.json`, `E1/f21_time.txt`, `LOG.md`, `RESULT.md`.
- Note on `h ≥ 4`: `L7` gives a certified **upper** bound `σ_up^(μ)(h)` (sufficient for H4), NOT a two-sided bracket on `σ_μ*(h)`; `RESULT.md` must report it strictly as an upper bound, never as an equality.

## 4. Literature status & novelty

`Fouvry–Ganguly (2014)` (`arXiv:1301.5507`, abstract read) and `F8-A3`/`F9-H1` (`Bombieri–Ghosh 2011`, `Arias de Reyna–van de Lune 2012`) are referenced for context. No zbMATH search for "Möbius twist Epstein zeta Leech" has been run here. **Novelty not established.**

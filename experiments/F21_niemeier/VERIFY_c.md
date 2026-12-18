# F21c VERIFY (2026-12-18, independent verifier of round F21c)

Verifier: Claude (Fable 5.2), a session that wrote nothing in F21 (neither the producer of §8 nor the verifier who
wrote `VERIFY.md` and found N1). Target: `RESULT.md` section "Round F21c" at `5dcec8c`, protocol `PREREG.md` §8 (tag
`prereg/F21-c` = `86b32d8`). No tier is promoted here; nothing was committed, pushed or tagged. Scripts and outputs:
`verify_c/`.

## Verdict: **accept_with_notes**

The run is reproduced byte for byte from a fresh clone at the tag. A(12.010), A(12.034), A(12.035) are recomputed with
independent code to 12 digits and lie inside the producer's balls. The proof of §8.1 is correct and I found no gap.
The enclosures of §8.2 are sound. 1.2 million samples of Im log G on eight lines never exceed 1.30 (bound 3.13, π).
The notes are about weak controls (N1), wording of "certified" (N2), and small precisions (N3-N7). None changes a number
or a verdict.

## 1. Provenance

| Check | Result |
|---|---|
| `git ls-remote --tags origin 'prereg/F21*'` | `prereg/F21-c` → `86b32d8` (lightweight tag, points to a commit); `main` → `5dcec8c` |
| Prereg before the run | commit `86b32d8` 12:39:55; `E2/start.txt` 12:39:55; `f21_e2.py` mtime 12:39:31; `e2_output.txt` finished 12:40:05; result commit `5dcec8c` 12:40:27. Commit and start are in the same second: the order inside it is not provable, the script file is 24 s older |
| Content of the tag commit | `PREREG.md` +31 lines (§8 only, 0 line deleted since `prereg/F21-b`), `E2/f21_e2.py` (new), `SHA256SUMS` |
| PREREG and script after the tag | unchanged (`git diff prereg/F21-c HEAD` on both: empty) |
| Single run, no addendum | E2 holds one output, one JSON, one CMD, one start file; no §9 in PREREG; LOG has one F21c line |
| `SHA256SUMS`, all `experiments/F21_niemeier/` entries | OK |
| `--dry` exercise before the freeze (PREREG §8.3) | disclosed; not checkable by me. It prints C1, C2 and A(20) only (code read) |

Re-run from a fresh clone:
```
git clone --branch prereg/F21-c https://github.com/xaviercallens/SocrateAI-Scientific-FrustratedOptimality clone   # 86b32d8
flock /mnt/data/xdev-cache/leech-olean/lean.lock taskset -c 2,3 nice -n 19 timeout 600 \
  /mnt/data/xdev-cache/venv-arb/bin/python3 -I clone/experiments/F21_niemeier/E2/f21_e2.py out.json
```
rc 0, 9.9 s. `out.json` is **byte-identical** to `E2/e2_results.json` (sha256 `c986aa27…04ac008`); stdout identical to
`E2/e2_output.txt` after removing the two timing fields. Copies: `verify_c/rerun_output.txt`, `verify_c/rerun_results.json`.
python-flint 0.9.0, mpmath 1.4.1.

## 2. Proof of §8.1, line by line

- **Which h have w_h < 0.** w_h = 1 − 24h·691/65520, exact: w_3 = 219/910 > 0, w_4 = −17/1365 < 0, w_h decreasing in h.
  So among 0, 2, 3, 4, …, 46 it is exactly h ≥ 4 (16 values). Correct.
- **Zero ⇔ G = w_h on Re s > 12.** L(Δ, s) ≠ 0 there (absolutely convergent Euler product for σ > 13/2), ζ(s) and
  ζ(s − 11) are finite (the pole s = 12 is outside). So Z_h(s) = L(Δ,s)·K·(G(s) − w_h) and the equivalence holds.
- **Definition of log G.** L_p(s)^{-1} = 1 − τ(p)p^{-s} + p^{11−2s} = (1 − α_p p^{-s})(1 − β_p p^{-s}), α_pβ_p = p^{11},
  |α_p| = |β_p| = p^{11/2} (Deligne; literature, not re-read by me). The four arguments z have modulus p^{-σ}, p^{11−σ},
  p^{11/2−σ} (twice), all < 1 for σ > 12, the largest being 2^{11−σ} (0.488 at σ = 12.035). |Log(1 − z)| ≤ |z|/(1 − |z|)
  and Σ_p p^{11−σ} < ∞ for σ > 12 give absolute convergence. exp(Log(1 − z)) = 1 − z for each factor, and exp is
  continuous, so exp of the sum is the convergent product, which is G(s). Pointwise: no analyticity or continuity of
  the branch is needed.
- **|Im Log(1 − z)| ≤ arcsin|z|, |z| < 1.** 1 − z lies in the closed disc of centre 1 and radius |z|, which is seen
  from 0 under the half-angle arcsin|z| (tangent lines), and the disc is in Re > 0 so the principal argument is that
  angle. Correct. The signs ± in front of the four logarithms do not matter for the bound.
- **Bound and propagation.** |Im log G(s)| ≤ Σ_p [arcsin p^{-σ} + arcsin p^{11−σ} + 2 arcsin p^{11/2−σ}] = A(σ) with
  σ = Re s exactly. Each term decreases in σ, so A decreases (finite only for σ > 12). Hence A(σ0) < π gives
  |Im log G(s)| ≤ A(Re s) ≤ A(σ0) < π for all Re s ≥ σ0.
- **"G(s) = w < 0 ⇒ |Im log G| ≥ π".** exp(log G(s)) = w < 0 forces Im log G(s) ∈ π + 2πℤ, whose elements have
  absolute value ≥ π. Correct.
- **Gaps looked for, none found:** zeros/poles of L(Δ, s) and ζ(s − 11) (above); the p = 2 factor at σ − 11 ≈ 1.035
  (modulus 0.488 < 1); the boundary Re s = σ0 (included, the bound is ≤ and the hypothesis is strict); h = 4 (covered,
  w_4 < 0, although its old bound 12.008 is better). The statement says nothing for 12 < Re s < 12.035.

## 3. Enclosures of §8.2 and the code

- **Prime zeta.** P(a) = Σ_{k≥1} μ(k)/k · log ζ(ka) for a > 1 (Möbius inversion of log ζ(x) = Σ_m P(mx)/m, absolutely
  convergent). Truncation: for x ≥ 2, 0 < log ζ(x) ≤ ζ(x) − 1 ≤ 2^{-x} + ∫_2^∞ t^{-x}dt = 2^{-x}(1 + 2/(x − 1)) ≤ 3·2^{-x};
  for k > 200 and a ≥ 1, ka ≥ 201 ≥ 2; so |E| ≤ 3 Σ_{k≥201} 2^{-k} = 3·2^{-200} = 6·2^{-201} (the factor 1/k is dropped,
  which only weakens the bound). Smallest a used is 1.010. The code adds `arb(0, 6*arb(2)**(-(K+1)))`, a ball of
  midpoint 0 and radius 1.87e-60 (checked). `assert a > 1` is a certified Arb comparison.
- **Remainder.** r(x) = arcsin x − x = x³/6 + 3x⁵/40 + … with positive coefficients, so r ≥ 0 and r(x)/x³ increases on
  (0, 1). For p > N: p^{-a} < x0 = N^{-a}, so 0 ≤ r(p^{-a}) ≤ C p^{-3a}, C = r(x0)/x0³, and
  Σ_{n>N} n^{-3a} ≤ ∫_N^∞ = N^{1−3a}/(3a − 1). Correct.
- **Encoding of [0, tail].** In python-flint 0.9.0 `arb(0, 1)` is the ball of midpoint 0 and radius 1.00000000186
  (the radius is rounded up to a 30-bit magnitude; checked: contains ±1, not 1.0001). `.upper()` returns an upper
  bound as an arb. `half + arb(0,1)*half` therefore encloses [−2e-9·tail, (1 + 2e-9)·tail] ⊇ [0, tail]: sound.
- **Precision and cancellation.** `x.asin() - x` loses relative accuracy (at a ≈ 12, x0 ≈ 1e-60 and r(x0) ≈ 1e-181 is
  far below the 160-bit resolution of x0), so C becomes a wide ball, but its upper bound is still valid and the tail is
  ≤ 1e-100 there. Where it matters (a ≈ 1.035) there is no cancellation problem: the output radius ≈ 1.4e-12 is half the
  tail bound C·N^{1−3a}/(3a − 1) ≈ 2.9e-12, not rounding. Measured true tail: 1.97e-13 (mutant m6 against my value),
  about 1/12 of the bound, as expected since the bound sums over all integers and not over primes. P(a) itself has no
  cancellation near a = 1.035 (log ζ(1.035) ≈ 3.4, radius < 1e-40).
- **Inputs.** σ enters as `arb(fmpq(m, 1000))`, an enclosure of the exact rational; `bool(a < PI)` is true only when
  certified. The sieve gives 9592 primes ≤ 10^5 (standard).

## 4. Independent recomputation (`verify_c/c1_recompute.py`, mpmath 40 digits, 77 s)

Different organisation: S(a) = Σ_{j≥0} c_j P((2j+1)a), c_j the Taylor coefficients of arcsin (no sieve, no
remainder/tail split), P = `mpmath.primezeta` (M1) or my own Möbius sum with K = 120 (M2).

| σ | producer (Arb ball) | verifier M1 | M1 − producer midpoint | M2 − M1 |
|---|---|---|---|---|
| 12.010 | 4.35785935674 ± 7.03e-12 | 4.357859356733455772649 | −6.5e-12 | −9e-40 |
| 12.034 | 3.16240265470 ± 1.29e-12 | 3.162402654698918627039 | −1.1e-12 | −2e-40 |
| 12.035 | 3.13456954525 ± 1.43e-12 | 3.134569545248775284048 | −1.2e-12 | −1e-40 |

All three values are inside the producer's balls (agreement 12 digits; the offsets are the half-width of the [0, tail]
interval, as they should be). π − A(12.035) = 0.0070231083; A(12.034) − π = 0.0208100. A(σ) = π at σ = 12.0347448221
(float root, mine). At 12.035 the three parts are S(σ − 11) = 3.111176803602, 2·S(σ − 11/2) = 0.023152638005,
S(σ) = 0.000240103642. A is decreasing on 12.005 … 12.295 (step 0.005).

M3, a coarse check that uses no zeta identity at all: direct float sum of arcsin(p^{-a}) over my own primes ≤ 10^7
(π(10^7) = 664579) plus E₁((a − 1) ln X) − (π(X) − li(X))X^{-a} for the rest. S(1.035) = 3.1112009 against 3.1111768
(difference 2.4e-5, the size expected from the neglected term); S(6.535) and S(12.035) agree to 1e-19. With M3 alone
A(12.035) ≈ 3.13459 < π. M3 is heuristic in its tail and is not a certificate.

## 5. Attempt to break the inequality (`verify_c/c3_sample.py`, numpy, own code, 116 s)

G = ζ(s)ζ(s − 11)/L(Δ, s) with my own τ (from q∏(1 − qⁿ)²⁴, n ≤ 400), Dirichlet sums for ζ(s) and L, Euler-Maclaurin
(N = 2000) for ζ(s − 11). Im log G on Re s = σ is the continuous argument along the line starting from 0 at t = 0
(G(σ) > 0, log G(σ) real). t = 0.01k ≤ 1500, 150 001 points per line. `verify_c/c4_check_G.py` checks G at six points
against Arb (`acb.zeta`): relative difference ≤ 1.8e-13.

| σ | A(σ) | max \|Im log G\| (t) | max of +Im log G (t) | min Re G | largest jump between samples |
|---|---|---|---|---|---|
| 12.035 | 3.134570 | 1.298086 (1379.39) | 1.265714 (1267.90) | 0.2520 | 0.273 |
| 12.040 | 3.006781 | 1.289074 (1379.39) | 1.256723 (651.02) | 0.2581 | 0.239 |
| 12.050 | 2.794978 | 1.271306 (1379.39) | 1.239657 (651.02) | 0.2700 | 0.192 |
| 12.060 | 2.623811 | 1.253871 (1379.39) | 1.222902 (651.02) | 0.2815 | 0.160 |
| 12.080 | 2.357904 | 1.219965 (1379.39) | 1.190315 (651.03) | 0.3034 | 0.119 |
| 12.100 | 2.155866 | 1.187292 (1379.39) | 1.158895 (651.03) | 0.3239 | 0.094 |
| 12.150 | 1.800518 | 1.110603 (1379.39) | 1.085028 (651.03) | 0.3603 | 0.061 |
| 12.200 | 1.559632 | 1.040385 (1379.39) | 1.017270 (651.03) | 0.3865 | 0.045 |

**0 violation.** The maximum is 41 % of A at σ = 12.035 and 67 % at σ = 12.2, never near π; G stays in the half-plane
Re G ≥ 0.25 on all eight lines, so the principal argument never wraps. The branch was re-derived for the three worst t
of each line by continuation in σ from σ = 40 (step 0.005): same values to 1e-9 (24 checks). Scope: t ≤ 1500 only; the
bound A is approached only when the phases of very many primes align, which no accessible t does. This sampling cannot
confirm the bound, it only fails to refute it; the argument of section 2 is what carries the claim.

## 6. Mutants (`verify_c/c2_mutants.py`: textual patches of the frozen script, run with the producer's command, 79 s)

| Mutant | C1 | C2 | C3 | A(12.035) | U_arg | caught by controls | caught by my recomputation (section 4) |
|---|---|---|---|---|---|---|---|
| m0 identity | ok | ok | ok | 3.13456954525 | 12.035 | — | — |
| m1 S(σ − 11/2) counted once | ok | ok | ok | 3.12299322625 | 12.035 | **no** | yes (−0.0116) |
| m2 arcsin x → x (S = P) | ok | **fail** | ok | 3.10522621549 | 12.034 | yes | yes (−0.0293) |
| m3 Möbius sign (μ(n) wrong when a prime factor > √n remains) | **fail** | **fail** | ok | 3.71612849884 | none | yes | yes |
| m4 K = 20, error bound left at 6·2^{-201} | **fail** | ok | ok | 3.13456952796 | 12.035 | yes | yes (−1.7e-8) |
| m5 S(σ − 10) for S(σ − 11) | ok | ok | **fail** | 0.46152842015 | 12.020 | yes | yes |
| m6 tail interval [0, tail] dropped | ok | ok | ok | 3.1345695452485783 | 12.035 | **no** | yes (−1.97e-13, at 40 digits only) |
| m7 S(σ − 11)/2 | ok | ok | **fail** | 1.57898114345 | 12.020 | yes | yes |

Five of seven are caught by C1-C3. m1 and m6 pass every control and leave HD1, HD2 and U_arg unchanged; they are
caught only by the independent recomputation (N1).

## 7. Overclaims in RESULT, section "Round F21c"

- Numbers quoted (P(2) to 2.5e-31, S(3) difference 4e-12, A(12.010) = 4.358, A(12.035) = 3.13456954525 ± 1.5e-12,
  margin 0.0070, A(12.034) = 3.1624, 10 s, first run): all match the output.
- "HD2 holds, with equality … gives nothing below 12.034": correct (A decreasing, A(12.034) > π certified). My float
  root is 12.03474.
- "unchanged for h = 4 (12.008), lowered for all h ≥ 5 (they were 12.083 to 12.525)": matches the Part B table.
- **"Ordering now certified at the top."** The chain is arithmetically right: 12.7253 = Lo(0) > 12.582 = U(2) ≥
  sup Re ρ(A1²⁴) ≥ 12.4350 = Lo(2) > 12.199 = U(3) ≥ 12.035 (h ≥ 5), 12.008 (h = 4). Lo(0), Lo(2), U(2), U(3), U(4)
  were reproduced by the earlier verifier (`VERIFY.md` §3-§5); I did not redo them. "Before this round the comparison of
  h = 2 with h = 6, 7 was undecided" is exact: old U(6) = 12.525 and U(7) = 12.462 are the only ones above 12.4350.
  Wording: see N2.
- **Drive sentence.** I read the Drive document itself (read-only, "Résultat Niemeier — σ\* et certification h=2 (v2)"):
  σ\* = 12.167 (h = 5), 12.174 (6), 12.176 (7), 12.177 (8), 12.176 (12), "13 → 46: 12.175 → 12.159 (décroissant)",
  tier X, Bohr criterion with primes ≤ 200. The RESULT sentence is correct; every σ\* the document gives for h ≥ 5,
  including the range 13 → 46, is above 12.035, so none is sup Re ρ if §8.1 is accepted. h = 46 was already refuted by
  U(46) = 12.083. The document says h = 9, 10 were not computed. See N3.
- "Still undecided … nothing is claimed to be sharp": accurate. No tier is promoted by the producer.

## 8. Notes

- **N1 (weak controls).** No control tests the assembly line `S(sig) + S(sig - 11) + 2 * S(sig - 11/2)` except C3, which
  only sees errors that move A(12.010) below π, and no control can see a missing tail enclosure. Mutants m1 (weight 2
  dropped) and m6 (tail dropped, an unsound but numerically invisible change) pass C1-C3. The real script has neither
  defect (code read, and section 4 agrees to 12 digits with a different formula), so the verdict stands; a control
  "A(20) or A(13) against a direct sum of the four arcsines over primes" would have closed this.
- **N2 (wording, "certified").** The ordering rests on three kinds of statements: Arb certificates (the two zeros
  behind Lo(0) and Lo(2), and the numbers A(12.035), m(σ)), and two hand proofs (criterion (ii) for U(2), U(3), U(4);
  §8.1 for h ≥ 5), each checked by one independent verifier and still tier C until Xav decides. The bullet just before
  says "if the proof in §8.1 is accepted"; the ordering bullet and the commit title ("certified as the two right-most")
  drop the condition. Suggested: "established, given criteria (ii) and §8.1". Also "zeros furthest to the right" means
  the supremum of real parts; for h ≥ 3 no zero with Re s > 12 has been exhibited at all.
- **N3 (Drive values).** The parenthesis "read by the verifier's report, not re-read by the producer" is fair, and the
  values are now confirmed against the document. The document's σ\* is a Bohr-type estimate of sup Re ρ for the same
  Z_h (its Leech control is compared with the bracket [12.686, 13.412]), so "are not sup Re ρ" is the right conclusion.
- **N4 (same-second timestamps).** Commit `86b32d8` and `E2/start.txt` both read 12:39:55; the lightweight tag has no
  date. The order is supported by the script mtime (12:39:31) and the output time (12:40:05), not proved.
- **N5 (small completions for §8.1, no error).** State that L(Δ, s) ≠ 0 and ζ(s − 11) is finite on Re s > 12; that
  A(σ) is finite only for σ > 12; that w_4 = −17/1365 and w_3 = 219/910 (so "h ≥ 4" is exact); that Deligne's bound is
  imported from the literature (tier L, cite it).
- **N6 (not sharp, as RESULT says).** For t ≤ 1500 the argument of G stays below 1.30 on Re s = 12.035; nothing here
  indicates where zeros for h ≥ 4 are, or whether any exist with Re s > 12.
- **N7 (scope of my checks).** The recomputation and the sampling are floating point, not a second certificate. M1 and
  M2 both rest on the Möbius formula for the prime zeta function (through different code); only M3 avoids it, at 2.4e-5.
  The Arb logic was reviewed and mutated, not re-implemented. Deligne's theorem is taken from the literature.

## Commands (verifier)

```
venv-arb/bin/python3 -I clone/experiments/F21_niemeier/E2/f21_e2.py out.json                      # 10 s (behind the flock)
venv-arb/bin/python3 -I verify_c/c1_recompute.py c1.json                                           # 77 s
venv-arb/bin/python3 -I verify_c/c2_mutants.py clone/.../E2/f21_e2.py <scratch>/mut venv-arb/bin/python3   # 79 s
python3 -I verify_c/c3_sample.py c3.json                                                           # 116 s (system python, numpy)
venv-arb/bin/python3 -I verify_c/c4_check_G.py c3.json                                             # 3 s
```
All under `taskset -c 2,3 nice -n 19`, one at a time, scratch in `/mnt/data/xdev-cache/f21cverify/`; total compute
about 5 min. Outputs: `verify_c/rerun_output.txt`, `rerun_results.json`, `c1_output.txt`, `c1.json`, `c2_output.txt`,
`c2_mutants.json`, `c3_output.txt`, `c3.json`, `c4_output.txt`.

**Request.** This report is by an AI verifier; the tier decision (B for the Arb number A(12.035) < π, the status of the
hand proof §8.1) is Xav's.

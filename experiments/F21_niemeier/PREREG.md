# F21 — Niemeier family: certified rebel zeros and zero-free half-planes (preregistration)

Date: 2026-12-18. Producer: Claude (Fable 5.2). Requested by Xav (plan of 2026-12-18, step 1-2). Frozen at tag
`prereg/F21` with the script `E1/f21_e1.py` before any run. No tier is promoted by the producer.

## 0. Origin and what is NOT in the repo
A Drive document ("Résultat Niemeier — σ* et certification h=2 (v2)", written in another Claude session) reports a
heuristic table σ*(h) (Bohr method, Tier X) and three h = 2 zeros "certified" by a script `niemcert/certify_niem.py`
that is not in this repo. At the time of this freeze the producer has read only that Drive document, not the files
`bohr_niemeier.py`, `PREDICTION_NIEMEIER.md`, `RESULTAT_NIEMEIER.md` that Xav downloaded at 11:48 (they are opened
only after the tag). F21 re-derives everything with its own code. Only `tau_list` is imported from
`experiments/F1_leech_zeros/leech_zeta.py`.

## 1. Object
For a Niemeier lattice with Coxeter number h (h = 0 for Leech): θ_h = E12 + (24h − K)Δ, K = 65520/691, hence for
Re s > 12, Z_h(s) = Σ a_h(n) n^{-s} = K ζ(s)ζ(s−11) + (24h − K) L(Δ, s), a_h(1) = 24h (number of roots).
Z_h(s) = 0 ⇔ G(s) := ζ(s)ζ(s−11)/L(Δ, s) = w_h := 1 − 24h/K. 24 lattices, 19 distinct h:
0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 16, 18, 22, 25, 30, 46.

## 2. Part A — zeros
Search (floating, NOT a certificate, can miss zeros): G on the lines σ ∈ {12.03, 12.1, 12.25, 12.45}, t = 0.05k ≤ 1500;
for each h, Newton from the local minima of |G − w_h| below 0.3|w_h| + 0.005 (at most 300 starts); candidates with
Re s > 12.003 kept; the three with largest real part are certified in Arb (200 bits) by the argument principle on a
square of half-side 1e-3 (then 1e-4, 1e-5), left edge > 12, winding in (0.5, 1.5) ⇒ exactly one zero in the square.
Lo(h) := largest certified left edge (a certified lower bound for sup Re ρ).
- **HA1.** Each of the three h = 2 centres of the Drive document (12.366224027678608 + 14.008192766624866 i,
  12.048772992845401 + 49.441283194600246 i, 12.192354941527365 + 95.014244914140776 i) is certified (one zero in the
  square of half-side ≤ 1e-3 around it). Falsified by one that is not.
- **HA2.** At least one zero with Re s > 12 is certified for h = 3. Not found within the box = negative within budget.
- Reported for every h: number of candidates, certified zeros, Lo(h). No exhaustivity claim anywhere.

## 3. Part B — zero-free half-planes
U(h) := smallest σ0 ∈ {12.001, 12.002, …, 14.000} at which one criterion is certified (Arb, 200 bits). Each
criterion, once true at σ0, holds for all σ ≥ σ0, and implies Z_h(s) ≠ 0 for Re s ≥ σ0:
- (i), h ≥ 1: Z_h(σ0) < 48h. Proof: a_h(n) ≥ 0 (vector counts), so |Z_h(s)| ≥ 24h − Σ_{n≥2} a_h(n) n^{-σ} =
  48h − Z_h(σ), and Z_h(σ) decreases in σ.
- (i0), h = 0: Z_0(σ0) < 2a(2)2^{-σ0} (F2's argument, expected to reproduce 13.412).
- (ii): |w_h| < m(σ0), m(σ) = ζ(2σ)ζ(2σ−22)/(ζ(σ)ζ(σ−11)ζ(σ−11/2)²). Proof: |ζ(s)| ≥ ζ(2σ)/ζ(σ) (Euler product),
  same for ζ(s−11); |L(Δ, s)| ≤ Π_p (1 − p^{11/2−σ})^{-2} = ζ(σ − 11/2)² (Deligne); so |G(s)| ≥ m(σ). m is increasing:
  ζ(2x)/ζ(x) = Π_p (1 + p^{-x})^{-1} increases, 1/ζ(σ − 11/2)² increases.
- (iii): |w_h| > M(σ0), M(σ) = ζ(σ)ζ(σ−11)ζ(σ−11/2)²/ζ(2σ−11)². Proof: |L(Δ, s)| ≥ Π_p (1 + p^{11/2−σ})^{-2} =
  (ζ(2σ−11)/ζ(σ−11/2))²; M is decreasing.
These proofs are the producer's (Tier C until checked by the verifier); the numbers are Arb.

**Producer's predictions, by hand before any computation:** U(4) ≈ 12.008 (criterion ii: ζ(2+2ε)/ζ(1+ε) ≈ 1.645ε);
U(3) ≈ 12.2; U(5) ≈ 12.2; U(2) ≈ 12.6; U(8) ≈ 12.4 (criterion i); U(46) ≈ 12.08 (criterion i); U(0) = 13.412.
- **HB1.** U(4) ≤ 12.02, U(3) ≤ 12.25, U(46) ≤ 12.12. If true, the Drive estimates σ*(4) ≈ 12.116, σ*(3) ≈ 12.270,
  σ*(46) ≈ 12.159 are above certified zero-free bounds, i.e. wrong as values of sup Re ρ. Falsified componentwise.
- **HB-min ("frustration is minimal at h = 4", certified form).** U(4) < Lo(h) for every h ≠ 4. Reported per h:
  true / false / undecided (no certified zero for that h). Producer's expectation: true for h = 0, 2; unknown for the
  others (the search may find nothing above 12.01 for some h).
- Reported: the bracket [Lo(h), U(h)] for sup Re ρ, and every Drive estimate outside its bracket.

## 4. Controls (any failure: code wrong, no verdict)
C1: the Leech zero 12.3840149465 + 23.3299595748 i (F1/F5, proved in Lean) is re-certified with h = 0 by this code.
C2: a_h(n) is a non-negative integer for n ≤ 40 and all h, a_h(1) = 24h, a_30(2) = 179280 (θ of E8³ = E4³).
C3: the square shifted by 0.05 from the first h = 2 centre has certified winding 0.

## 5. Scope
Says nothing on sup Re ρ beyond the brackets; "Lo" depends on a non-exhaustive search; criteria (ii)/(iii) are not
sharp (the three Euler factors at a prime share one phase). No novelty claim: linear combinations of Euler products
are classical (Davenport-Heilbronn, Saias-Weingartner, Booker-Thorne, Righetti); a literature check on the Niemeier
family itself is not done.

## 6. Run
`flock /mnt/data/xdev-cache/leech-olean/lean.lock taskset -c 2,3 nice -n 19 timeout 1800
/mnt/data/xdev-cache/venv-arb/bin/python3 -I E1/f21_e1.py /mnt/data/xdev-cache/f21/e1_results.json`. Budget 30 min;
the script stops starting new h at 1320 s and reports the rest as "not run". Before the tag only: `py_compile` and a
timing call of the building block (200 evaluations of ζ·ζ and 200 exponentials, no τ, no metric: 0.47 s).

## 7. Dated addendum (2026-12-18 ~12:25 CET), after run 1 — before any re-run

Run 1 (tag `prereg/F21`, 12:0x, 314 s, `E1/e1_output.txt`, `E1/e1_results.json`) is **void for verdicts: control C1
failed** (the Leech zero at 12.3840149465 + 23.3299595748 i was not re-certified), and two of the three HA1 centres
were not certified either. Diagnosis (scratchpad, `|Z|` and one segment ball printed): the zeros are there
(|Z_h(centre)| ≤ 1e-9); the routine returned "a segment ball contains 0" because Arb's enclosure of ζ(s − 11) over a
ball of radius ρ has radius ≈ 8ρ, giving a Z-enclosure of radius ≈ 0.05 at ρ = 6e-5, larger than |Z| ≈ |Z′|·1e-3 on
the square. Both scale linearly with the half-side, so the preregistered ladder (1e-3, 16), (1e-4, 16), (1e-5, 16),
which only shrinks the square, cannot help. This is the producer's parameter error (F1's `certify_Z.py` used 32
segments per side with half-side 1e-2 and passed).

Change, the only one: the ladder becomes (half-side, segments per side) = (1e-3, 64), (1e-3, 256), (1e-4, 256).
Script `E1/f21_e1b.py` = `f21_e1.py` with that line (diff: 2 lines). Hypotheses, controls, search, Part B unchanged.

Disclosure: the producer has seen the run-1 output before this addendum, including Part B (which does not use the
certification routine): U(h) values, and that the search returned no candidate for any h ≥ 3. Neither is tuned by
the change. The search is NOT modified, although it found nothing for h ≥ 3: a wider search would be a new round.
Expected reason, to be checked by the verifier (Tier C): for w_h < 0 a zero needs arg ζ(s−11)ζ(s)/L(Δ,s) = π, and
|arg ζ(1+ε+it)| ≤ Σ_p arcsin(p^{-1-ε}) grows only like log log of the primes involved, so such zeros sit at
astronomical heights; for h = 3 a zero needs |ζ(1+ε+it)| ≈ 0.24, not reached for t ≤ 1500.

## 8. Round F21c (2026-12-18, frozen at tag `prereg/F21-c` before the run): the argument criterion
Origin: note N1 of `VERIFY.md` (the verifier's own finding, floating point, Tier C). The producer of this round is
Claude (Fable 5.2); it needs a verifier other than both.

### 8.1 Statement to certify
Let w_h = 1 − 24h/K < 0 (that is h ≥ 4) and Re s = σ > 12. With the Euler products and Deligne's bound
(L(Δ,s) = Π(1 − α_p p^{−s})^{−1}(1 − β_p p^{−s})^{−1}, |α_p| = |β_p| = p^{11/2}),
log G(s) := Σ_p [−Log(1 − p^{−s}) − Log(1 − p^{11−s}) + Log(1 − α_p p^{−s}) + Log(1 − β_p p^{−s})] (principal
logarithms; the series converges absolutely and exp of it is G). For |z| < 1, |Im Log(1 − z)| ≤ arcsin|z|. Hence
|Im log G(s)| ≤ A(σ) := S(σ) + S(σ − 11) + 2S(σ − 11/2), S(a) = Σ_p arcsin(p^{−a}), and A is decreasing.
A zero of Z_h is a solution of G(s) = w_h < 0, which forces Im log G(s) ≡ π (mod 2π), so |Im log G(s)| ≥ π.
**Therefore: if A(σ0) < π, then Z_h has no zero with Re s ≥ σ0, for every h ≥ 4.**

### 8.2 Computation (script `E2/f21_e2.py`, Arb 160 bits)
S(a) = P(a) + Σ_p r(p^{−a}), r(x) = arcsin x − x ≥ 0, P the prime zeta function.
P(a) = Σ_{k≤200} μ(k)/k · log ζ(ka) + E with |E| ≤ Σ_{k>200} log ζ(ka)/k ≤ 3Σ_{k>200} 2^{−ka} ≤ 6·2^{−201} (a ≥ 1; uses
log ζ(x) ≤ ζ(x) − 1 ≤ 3·2^{−x} for x ≥ 2). Σ_p r(p^{−a}): exact for p ≤ 10^5; the rest lies in
[0, C·N^{1−3a}/(3a−1)], C = r(x0)/x0³ at x0 = N^{−a} (r(x)/x³ increases on (0,1); Σ_{n>N} n^{−3a} ≤ N^{1−3a}/(3a−1)).
Grid: σ = 12.020, 12.021, …, 12.060.

### 8.3 Hypotheses and controls
- **HD1.** A(12.035) < π is certified (the verifier's float value: 3.1346). Falsified if the ball is not below π.
- **HD2.** U_arg := the smallest grid σ with A(σ) < π certified satisfies U_arg ≤ 12.035. Reported whatever it is.
  Consequence if the controls pass: U(h) can be replaced by min(U(h), U_arg) for h ≥ 4. Nothing is claimed for
  h = 0, 2, 3 (w_h > 0), nor that U_arg is sharp.
- C1: P(2) = 0.452247420041065498506543364832… (published) to 1e-28. C2: S(3) by the formula against the direct
  sum over p ≤ 10^5, agreement 1e-9. C3 (non-vacuity): A(12.010) > π certified, so the criterion does not hold
  trivially everywhere. Any control failure: no verdict.
- Before the freeze the script was exercised with `--dry` (controls C1, C2 and A(20), no value in the metric range).
Budget 10 min, usual command line, output `/mnt/data/xdev-cache/f21c/e2_results.json`.

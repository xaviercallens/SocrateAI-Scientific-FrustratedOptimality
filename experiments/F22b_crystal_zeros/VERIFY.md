# F22b VERIFY (2026-12-18) — verdict: **accept_with_notes**

Verifier: Claude (Fable 5.2), a separate session that wrote nothing in F22/F22b. Same model family as the producer,
so independence is by method and by code, not by model. No tier promoted; nothing committed, pushed or tagged.

**Verdict.** HC1 is confirmed: each of the three claimed centres has exactly one (simple) zero in the open disc of
radius 1e-8, all with Re s > 3/2. The producer's run reproduces byte for byte, the derivation of PREREG §2-§3 is
correct apart from one incomplete justification (N1, repaired below, conclusion unchanged), and a third method
written here (shell enumeration + incomplete gamma, mpmath 50 digits, free split parameter) relocates the three
zeros at distance < 3e-14 from the centres. Seven mutants of the producer's evaluation are all caught. The notes
are about wording, provenance precision and one missing step, not about the result.

## 1. Provenance
| Check | Finding |
|---|---|
| Tags on origin | `prereg/F22` → 5a1b77a, `prereg/F22-b` → 5b5e806 (`git ls-remote`); lightweight tags |
| Tree at `prereg/F22` | `PREREG.md`, `LOG.md`, `E1/f22_e1.py` only: no output |
| Tree at `prereg/F22-b` | adds `CMD.txt`, `start.txt`, `e1_output.txt`, `e1_time.txt` (run 1), `f22_e1b.py`, addendum §7: no run-2 output |
| Order | commit 5a1b77a 12:28:26, `start.txt` 12:28:26; commit 5b5e806 12:31:27, `start_e1b.txt` 12:31:27; run-2 outputs first appear in 70bb63f (12:32:03) |
| `f22_e1.py` vs `f22_e1b.py` | 3 lines: docstring title, the range assertion (`< 3` → `< arb("4.5")`), the C1 test. `f22_e1.py` is unchanged between the two tags |
| Crash report | honest: `e1_output.txt` holds one line (C1, `ok: False`), `e1_time.txt` holds the traceback (assertion in `Lam` reached from C2 at s = 4). No zero was evaluated in run 1 |

Addendum §7 is a legitimate repair of control code, not a rescue: neither change touches the evaluation of F or the
Rouché test, no metric existed when it was written, and both changes are mathematically right (the ball
[1.747564594633182190636212 ± 3.6e-26] cannot contain a 22-digit truncation; t^3.5 ≤ e^{πt/4} for t ≥ 80, checked
in `verify/v_theta_convention_output.txt`). Limits of what git can show: commit and start times coincide to the
second, and the time at which the tags were pushed is not recorded, so "frozen before the run" rests on the
producer's timestamps, as usual in this repo.

## 2. Re-run from a fresh clone
```
git clone https://github.com/xaviercallens/SocrateAI-Scientific-FrustratedOptimality /mnt/data/xdev-cache/f22verify/clone
git -C … checkout prereg/F22-b        # 5b5e806; sha256(f22_e1b.py) = 5d5c4766… = the file in main
flock /mnt/data/xdev-cache/leech-olean/lean.lock taskset -c 2,3 nice -n 19 timeout 1800 \
  /mnt/data/xdev-cache/venv-arb/bin/python3 -I clone/experiments/F22_crystal_zeros/E1/f22_e1b.py /mnt/data/xdev-cache/f22verify/out.json
```
rc 0, 10.6 s (python-flint 0.9.0). `out.json` is byte-identical to `E1/e1b_results.json` (`cmp`); stdout is
identical to `E1/e1b_output.txt` except the elapsed-seconds stamps. Copies: `verify/rerun_output.txt`,
`verify/rerun_out.json`.

## 3. Review of PREREG §2 (evaluation) — correct
- Σ_{x∈Z³}(−1)^{x1+x2+x3}q^{|x|²} = θ4³: product of three one-dimensional sums. Diamond: D3 gives (θ3³+θ4³)/2;
  (Z+½)³ gives θ2³ and the reflection x1 → −x1 exchanges the two parity classes of (Z+½)³ while keeping the norm,
  so D3+(½,½,½) gives θ2³/2. Both identities also checked against brute lattice sums (differences ≤ 4e-50).
- Jacobi θ3(1/t)=√t θ3(t), θ4(1/t)=√t θ2(t), θ2(1/t)=√t θ4(t), hence Θ_diam(1/t)=t^{3/2}Θ_diam(t): correct, checked
  numerically with q-series (≤ 1.4e-51), and independently from Poisson summation with the structure factor computed
  shell by shell (the dual shell table of diamond equals the direct one for 4|x|² ≤ 400).
- Mellin + splitting at t = 1. NaCl: ∫_0^1 t^{s−1}(θ4³−1)dt = −1/s + ∫_1^∞ u^{1/2−s}θ2³du, no second polar term
  because the dual support Z³+(½,½,½) misses 0. Diamond: −1/s − 1/(3/2−s). Both as stated.
- Tail. At t = 1 (worst case): (θ3³−1)/q = 6.534, (1−θ4³)/q = 5.496, θ2³/q^{3/4} = 8.045, so 7q, 7q, 9q^{3/4} hold.
  |Integrand| ≤ t^a(7q + 9q^{3/4}) (NaCl), 2t^a(14q + 9q^{3/4})/2 (diamond), 2t^a·7q (Z³), each ≤ 24·t^a·e^{−3πt/4},
  where a = largest real part of an exponent of t, a ≤ 2 (range asserted in run 1) or ≤ 3.5
  (addendum), t^a ≤ e^{πt/4} for t ≥ 80, so |tail| ≤ 24·(2/π)e^{−πT/2} = 15.28 e^{−πT/2} ≤ 16 e^{−40π} = 4.3e-54. Correct.
  The script adds it as a box on both real and imaginary parts.
- `acb(0).modular_theta(i t)`: entries [1],[2],[3] equal θ2, θ3, θ4 at nome e^{−πt} in the stated convention to
  < 5e-45 at t = 0.6, 1, 1.3, 7.25, 80 (`verify/v_theta_convention.py`, q-series summed in mpmath). On a ball of t
  that leaves Re t > 0 the function returns non-finite balls, and `log` receives the `analytic` flag, so the
  holomorphy requirement of `acb.integral` is met.

## 4. Review of PREREG §3 (Rouché) — correct, one step missing (N1)
- |F(s)| ≤ Σ|a_x||x|^{−2σ} = F_abs(σ), σ = Re s, with F_abs = Z³ zeta for charged NaCl (|±1| = 1) and the diamond
  zeta itself for diamond: right majorants. The disc |s−c| ≤ 0.2 lies in Re s > 3/2 (asserted in the script).
- **N1.** "F_abs(σ) ≤ F_abs(Re c − R) for σ ≥ Re c − R" is immediate for Z³ (every |x| ≥ 1) but not for diamond:
  its 4 nearest neighbours have |x|² = 3/4 < 1, so their term 4·(4/3)^σ *increases* with σ. The bound is still true:
  F_abs is convex in σ (sum of exponentials), so its maximum on [Re c − R, Re c + R] is at an endpoint, and the right
  endpoint is far smaller (19.89 vs 175.64; 18.80 vs 88.33, `verify/v_third_output.txt`). Without any evaluation:
  the increase of the first shell over the interval is ≤ 0.77, the decrease of the shell |x|² = 2 alone is ≥ 0.97.
  The prereg text should say this; M is right as computed and the Rouché margin is 5 orders of magnitude anyway.
- Cauchy: |a_n| ≤ M/R^n gives |F(s) − F(c) − F′(c)(s−c)| ≤ M r²/(R(R−r)) on |s−c| = r. Correct.
- Central difference: D − F′(c) = Σ_{n odd ≥ 3} a_n e^{n−1}, bounded by M e²/(R(R²−e²)) ≤ M e²/(R−e)³. Correct.
- Rouché against g(s) = F′(c)(s−c): the script's inequality implies |F − g| < |g| on the circle (it even counts the
  finite-difference error twice). g has one simple zero in the open disc, the strict inequality excludes zeros on
  the circle, so F has exactly one zero in the open disc, counted with multiplicity, hence simple. `lhs < rhs` on
  Arb balls is a certain comparison. Conclusion correctly drawn.

## 5. Third method (`verify/v_third.py`, 79 s, mpmath 1.4.1, 50 digits)
Lattice vectors enumerated in a ball; dual side by Poisson summation with numerically computed structure factors;
π^{−s}Γ(s)F(s) = Σ w Γ(s, πα|x|²)(π|x|²)^{−s} + Σ w* Γ(3/2−s, π|y|²/α)(π|y|²)^{s−3/2} − α^s/s + w*(0)α^{s−3/2}/(s−3/2).
No theta function, no numerical integration. Self-checks: Poisson identity by brute sums ≤ 1.1e-50; results
independent of α ∈ {0.7, 1, 1.45} to ≤ 1.6e-42. Newton from starting points rounded to 2 decimals:

| | zero found (first 25 digits) | \|ρ − centre\| | \|F′(ρ)\| (producer) | \|F(centre)\| (producer) |
|---|---|---|---|---|
| NaCl | 1.752097386165375620467412 + 9.416457098771718334557414 i | 4.7e-15 | 6.63079544 (6.6307954) | 3.1068659e-14 (3.10687e-14) |
| diamond | 1.736785829725115360460614 + 16.34842021871222375721331 i | 2.4e-14 | 9.00629561 (9.0062956) | 2.1800641e-13 (2.18006e-13) |
| diamond | 1.775303328310491440395580 + 22.21757713108050930099073 i | 9.4e-15 | 9.35886452 (9.3588645) | 8.8084352e-14 (8.80844e-14) |

|F(centre)| = |F′(ρ)|·|centre − ρ| to all printed digits in each case: the centres are 14-digit roundings of
simple zeros. Other values:

| Quantity | verifier | producer |
|---|---|---|
| Madelung NaCl, −F(1/2) | 1.74756459463318219063621203554439740348516 | 1.747564594633182190636212 ± 3.6e-26 |
| F_NaCl(4) | −5.34556577330410305469663 | −5.34556577330410 ± 3.1e-15 |
| F_diam(4) | 13.6909866476136507574895 | 13.6909866476137 ± 4.9e-14 |
| M = F_abs(Re c − R) | 124.442528517, 175.635044775, 88.3287697524 | 124.443, 175.635, 88.3288 |
| \|F\|, \|F′\| at 1.9 + 9.4 i (C3) | 0.8875351385, 5.356493084 | 0.887535, 5.3564931 |

The Madelung value agrees with OEIS A085469 (fetched today: 1.74756459463318219063621203554439740348516143662…)
on all 42 digits printed. Diamond functional equation Λ(s) = Λ(3/2 − s), with α = 0.75 on one side and 1.3 on the
other: relative differences 6e-50, 1.4e-49, 4.5e-46 at s = 0.31+2.7i, 1.13−5.3i, 2.2+11.9i; negative control
(charged NaCl, same test) 1.75. Caveat: in a splitting formula this check is only as independent as the dual
weights, which here come from the structure factor, not from an assumed self-duality.

## 6. Mutants (`verify/v_mutants.py`)
The producer's definitions are executed after a textual mutation and F is compared with the third-method values at
8 points (s = 1/2, 4, the centres, 1.2+3.3i); threshold 1e-20. Unmutated: max difference 5.5e-30 (limited by the 30
digits stored), not flagged.

| Mutant | caught | smallest flagged difference |
|---|---|---|
| θ2 ↔ θ4 swapped | yes (4 NaCl points) | 63 |
| diamond: all of Z³+½ instead of D3+(½,½,½) | yes (4 diamond points) | 11 |
| polar term −1/s missing | yes (8/8) | 2.0 |
| diamond polar term −1/(3/2−s) missing | yes (4 diamond points) | 6.5 |
| NaCl uncharged (θ3 for θ4) | yes | 0.15 |
| t^{−s} for t^{1/2−s} in the NaCl dual term | yes | 0.045 |
| integral stopped at T = 3, tail bound kept | yes (8/8) | 0.0028 |

## 7. Notes
- **N1** (above): the monotonicity of the diamond majorant needs the convexity argument; add it to PREREG/RESULT.
- **N2. Centres.** PREREG §3 says "c = the centre claimed in CLAIMS.psv". CLAIMS.psv B-006 gives the diamond
  imaginary parts with 11 decimals (16.34842021871, 22.21757713108, as quoted in PREREG §0); the script and RESULT use
  13 decimals (…7122, …0805) whose source is not stated. The two discs are different sets. Running the producer's
  unchanged `certify()` on the 11-decimal centres also certifies (lhs 2.0e-11 < 9.0e-8 and 5.0e-12 < 9.4e-8,
  `verify/v_claims_centres_output.txt`), so the other session's claim as written is confirmed too; RESULT should say
  which centres were used and why.
- **N3. Addendum wording.** §7 says the new C1 test is "as §4 states it in words"; §4 says "encloses", which is what
  run 1 tested. The new test (|value − 22-digit decimal| < 1e-20, radius < 1e-19) is the sensible reading and is
  weaker than literal enclosure; say so. The ball does enclose the true constant (OEIS digits above).
- **N4. Clock.** §7 is dated "~12:40 CET"; its commit is 12:31:27 and the verifier's re-run started at 12:37:44. Erratum.
- **N5. LL.md.** §7 announces a lesson "for LL"; `LL.md` has no F22 entry yet (AGENTS rule 6).
- **N6. C2 tail comment.** "8 points per unit volume, 8·4π·39^{−5}/5" is a heuristic bound, not a proof; harmless
  for a control (actual differences 5.7e-13 and 1.1e-8, against 3e-7).
- **N7. Wording in RESULT.**
  - "shares no code and no special function with the other session's scripts" was not checked here (the archive is
    outside the repo; only CLAIMS.psv was read). My third method is, by construction, in the same family as that
    session's route (shells + incomplete gamma), written without reading their scripts.
  - Side remark, attribution: reasonable. Cohn, Kumar, Schürmann, *Ground states and formal duality relations in the
    Gaussian core model*, Phys. Rev. E 80, 061116 (2009), arXiv:0911.2169, Proposition 1: "The D_n^+ structure is
    formally self-dual when n is odd or a multiple of four" (read today; D_3^+ is the diamond packing). Their
    definition uses average pair sums; for diamond the radial pair sum equals the sum from one point because
    D3+v and D3−v have the same norms, so Θ(1/t) = t^{3/2}Θ(t) follows. RESULT gives no precise reference: add it
    before any use in the paper (tier L requires it). Nothing is presented as new, correctly.
  - "no Euler product" is asserted, not shown, in this experiment. It is true in the naive sense (the support
    {3, 8, 11, 16, 19, …} of the coefficients in 4|x|² is not multiplicative) but should be worded as such or dropped.
  - "rebel zero" is a local term. Zeros of Epstein-type zeta functions inside the half-plane of absolute convergence
    are classical (Davenport–Heilbronn 1936 for class number > 1; cited from memory, not read), so the phenomenon
    itself is not new; RESULT makes no novelty claim, keep it that way in the paper.
- The functional equation in the side remark stays Tier C in RESULT; the numerical checks of §5 support it and
  the proof in §3 above is elementary, but tier assignment is Xav's.

## 8. Files (`verify/`)
`v_third.py` → `v_third_output.txt`, `v_third.json`; `v_theta_convention.py` → `v_theta_convention_output.txt`;
`v_mutants.py` → `v_mutants_output.txt`, `v_mutants.json`; `v_claims_centres.py` → `v_claims_centres_output.txt`;
`rerun_output.txt`, `rerun_out.json`. All runs under `flock … taskset -c 2,3 nice -n 19`, one at a time, about
2.5 min of compute in total; scratch and the clone in `/mnt/data/xdev-cache/f22verify/`.
```
PY=/mnt/data/xdev-cache/venv-arb/bin/python3; V=experiments/F22b_crystal_zeros/verify; S=/mnt/data/xdev-cache/f22verify
$PY -I $V/v_third.py $S/v_third.json
$PY -I $V/v_theta_convention.py
$PY -I $V/v_mutants.py $S/clone/experiments/F22_crystal_zeros/E1/f22_e1b.py $V/v_third.json $V/v_mutants.json
$PY -I $V/v_claims_centres.py $S/clone/experiments/F22_crystal_zeros/E1/f22_e1b.py
```

**Request.** Tier decision (B is the tier the producer names as reachable) is for Xav; this file promotes nothing.

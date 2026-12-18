# F20 round 1 — VERIFY (independent verifier)

Verifier: Claude (Opus 5.5), a separate agent that wrote nothing in F20 (PREREG, script, LOG, RESULT are the
producer's). Date 2026-12-18. The aim was to refute the producer's report. No tier is promoted here (AGENTS.md
rule 3): tier decisions are Xav's.

## Verdict: **accept_with_notes**

- The preregistered round-1 result is reproduced **byte-for-byte** from a fresh clone at `prereg/F20`. It is also
  reproduced **independently** at all 120 grid points: my own mpmath lattice sums and finite differences agree with
  the producer to ≤ 1.1e-16 relative, which is the precision of the producer's JSON floats. All 120 verdicts agree:
  H-meta holds at 120/120, M3 = 0.827339 at (30, 1), and H-scale is FALSIFIED with a normalised spread of 4.45e4.
- **Main note (substantive, outside the grid):** RESULT.md's "open point" (whether lim_{a→∞} g(a) < g(1)) is
  answered **negatively** by my exploratory computation. This is not preregistered, and it is mpmath floating point
  with a truncation bound, not Arb. g(a) = D(a)/h_Bain(a) grows without bound. δ_FB/δ_loc crosses 1 at (a, b = 1)
  for a* ∈ [48.3295, 48.3296]. **H-meta fails** at (50, 1), (60, 1), (60, 3) and (100, 9). In those cases m.c.c.
  becomes a Bain saddle (δ_loc) while it still beats FCC/BCC. "Metastable before destabilised" is therefore a
  property of the grid a ≤ 30, not of the family. RESULT.md must say so before any wider wording is used.

## 1. Provenance and re-run of the producer's script

Commands, all from `/mnt/data/xdev-cache/tmp/claude-1000/s/994425728466/scratchpad/f20verify/` (S below):

```
git clone https://github.com/xaviercallens/SocrateAI-Scientific-FrustratedOptimality S/clone
git -C S/clone rev-list -n1 prereg/F20            -> 4aba9228a31c362c30383de24eeaca0d09f06430
git -C S/clone show --stat prereg/F20             -> SHA256SUMS, E1/f20_e1.py (new, 153 lines), PREREG.md (+68: §6) in ONE commit
sha256 f20_e1.py at prereg/F20 / main / local     -> 9d5f9e64…13f19 (all three identical; = LOG.md)
git diff prereg/F20 main -- E1/f20_e1.py F9_frontier/H2/{arbtheta,hess}.py   -> empty
commit times: 4aba922 07:15:37, E1/start.txt 07:15:42, results commit 59856cc 07:17:11   (run after the freeze)
grep F20 SHA256SUMS | sha256sum -c                -> 9/9 OK
diff -r clone/experiments/F20_mcc_robustness  local copy   -> identical
```

Re-run, exactly as in E1/CMD.txt but writing to scratch (checkout `prereg/F20`):

```
flock /mnt/data/xdev-cache/leech-olean/lean.lock taskset -c 2,3 nice -n 19 timeout 1800 \
  /mnt/data/xdev-cache/venv-arb/bin/python3 -I S/clone/experiments/F20_mcc_robustness/E1/f20_e1.py S/e1_results.json
rc = 0
diff (stdout without timing fields) vs E1/e1_output.txt  -> identical
cmp S/e1_results.json E1/e1_results.json                 -> identical (sha256 0ac53d25…84fd, = LOG.md)
```

Environment: python-flint 0.9.0, mpmath 1.4.1 (`venv-arb`).

## 2. Independent recomputation (my own code, no import of arbtheta.py / hess.py / f20_e1.py)

Script: `experiments/F20_mcc_robustness/verify/f20_verify.py` (sha256 `c1f3d49c…3586`). Run:
`taskset -c 2,3 nice -n 19 /mnt/data/xdev-cache/venv-arb/bin/python3 -I verify/f20_verify.py E1/e1_results.json [mode]`
(mode `none` takes 153 s).

Method:
- The lattices are explicit Cartesian bases. BCT(A, C) has basis √A e1, √A e2, (√A/2, √A/2, √C/2), with FCC, BCC
  and mcc as in the repository convention, and det = 1 checked to 1e-60.
- Dual lattices come from B^{-T}. Isoduality is **not** assumed but checked. θ_{mcc*} − θ_{mcc} is ≤ 2e-69
  relative and θ_{FCC*} − θ_{BCC} is ≤ 4e-71 relative, at every scale.
- θ_L(c) − 1 is a sum over all lattice vectors x ≠ 0 with |x|² ≤ R², where πcR² = 330. The vectors are enumerated
  in an index box that provably contains the ball. The rigorous tail bound uses the counting
  #{|x| < r} ≤ (4/3)π(r + diam P)³ with a polynomial weight that covers the derivative formulas. That bound is
  ≤ 8.6e-134 absolute at every scale, against values of D ≥ 8.6e-49. Enlarging the cutoff ×1.5 changes D and
  h_Bain by 0.0 relative at c = 1 and c = 30.
- mp.dps = 70. Second derivatives of t ↦ T_c(exp(tE)L), with (exp(tE)L)* = exp(−tE)L*, are computed two ways:
  - central finite differences with step h = 1e-15 (exp(tE) by mpmath `expm`);
  - the closed form Σ e^{−πcq}[(2πc xᵀEx)² − 4πc xᵀE²x].

  The two agree to ≤ 1.5e-27 relative at every scale. The directions are E1 = Bain, E2 = diag(1,−1,0)/√2,
  E3 = xy and E4 = xz.
- The gradient at mcc is ≤ 3e-68 × (T − 2) in all four directions, so criticality is confirmed.

Per-scale values (mine; the producer's `e1_output.txt` agrees on every printed digit):

| c | D(c) | T_c(mcc)−2 | Bain/scale | x²−y²/scale | xy/scale | xz/scale |
|---|---|---|---|---|---|---|
| 1 | −7.78141757383e-4 | 0.4638506741 | −0.338516964 | 2.76088404 | 2.76088404 | 5.64468764 |
| 3 | −3.73646409175e-6 | 1.963916668e-4 | −3.75645862 | 39.0286895 | 39.0286895 | 101.367325 |
| 9.8 | −2.42237790418e-17 | 1.159843451e-15 | −0.3028884 | 431.569631 | 431.569631 | 1286.81079 |
| 10 | −9.17936307472e-18 | 5.432062294e-16 | +0.707912774 | 450.123127 | 450.123127 | 1341.10766 |
| 10.7 | −4.20136903845e-20 | 3.819289541e-17 | +4.65418021 | 518.22658 | 518.22658 | 1539.88398 |
| 12 | 9.80438068079e-21 | 2.759515734e-19 | 13.6193218 | 657.719373 | 657.719373 | 1945.15022 |
| 30 | 8.65509480867e-49 | 6.247144032e-49 | 337.914405 | 4308.03551 | 4308.03551 | 12401.0645 |

(The full list for all 23 scales is in the script output.) Independent confirmations:
- x²−y² = xy at every scale. This is expected: isoduality composed with the 45° rotation swaps B1g and B2g.
- The **non-Bain entries are > 0 at all 15 b**.
- The Bain entry is **< 0 for every b ≤ 9.8 and > 0 for b ∈ {10, 10.5, 10.7}**, so δ_loc = ∞ there, as claimed.

Grid comparison, all 120 points (δ_FB = D(a)/(−D(b)), δ_loc = min over negative entries of h_a/(−h_b), ratio,
normalised δ_FB):

```
WORST relative deviation vs producer (120 points): dFB 1.07e-16, dloc 9.97e-17, ratio 1.60e-16, norm 1.02e-16
verdict mismatches vs producer: 0
H-meta holds at 120/120; max ratio over finite dloc = 0.827339029 at ('30', '1')
abs spread dFB = 1.71025e+45; normalised spread = 44532.9 (min 0.0282814 at (10.8, 6), max 1259.45 at (30, 10.7))
```

Sample points requested (mine; the producer's values agree to ≤ 1e-16):

| (a, b) | δ_FB | δ_loc | δ_FB/δ_loc | normalised δ_FB |
|---|---|---|---|---|
| (10.8, 1) | 4.657265755e-17 | 8.771007542e-16 | 0.053098412 | 0.82648386 |
| (12, 3) | 2.623972943e-15 | 5.094325495e-15 | 0.5150776 | 1.8674524 |
| (30, 1) | 1.112277387e-45 | 1.34440338e-45 | 0.82733903 | 825.86637 |
| (30, 9.8) | 3.572974635e-32 | 6.009055415e-31 | 0.059459838 | 66.335772 |
| (11, 10.7) | 1.902275184 | ∞ | 0 | 5.9346374 |
| (16, 6) | 1.383219844e-16 | 2.006735376e-16 | 0.68928861 | 4.1183264 |
| (10.8, 9.8) | 1.496055984e-3 | 0.3920361339 | 3.8161176e-3 | 0.066385371 |
| (12, 1) | 1.259973596e-17 | 2.393479581e-17 | 0.5264192 | 21.179064 |
| (13, 8) | 8.873427635e-9 | 1.827084462e-8 | 0.48566051 | 1.5274789 |
| (20, 9.5) | 8.516402015e-17 | 3.324950081e-16 | 0.25613624 | 16.736243 |
| (24, 10) | 3.919052661e-22 | ∞ | 0 | 44.748305 |
| (30, 10.7) | 2.060065357e-29 | ∞ | 0 | 1259.4533 |

## 3. Mutants (the comparison must fail on wrong code)

Same script, run with mode `bccOnly` / `noDual` / `signflip` / `swapBCC`:

| Mutant | Change | Worst deviation vs producer | Verdict mismatches | Caught? |
|---|---|---|---|---|
| bccOnly | D = 2θ_BCC − 2θ_mcc (forgets FCC + FCC*) | δ_FB 8.9e2 relative | 120/120 (H-meta "fails" everywhere) | yes |
| noDual | θ_L in place of θ_L + θ_{L*} (D and Hessian) | δ_FB 5.4e2, δ_loc ∞ | 120/120; mcc no longer critical (∣grad∣/scale = 9 at c = 12) | yes |
| signflip | D → −D and H → −H | δ_loc ∞, ratio 17 | 120/120 | yes |
| swapBCC | BCC in place of FCC in D | 1.07e-16 (identical) | 0 | **no, by design**: T_c(BCC) = T_c(FCC) for a self-dual energy (FCC* = BCC, checked to 4e-71). This is not an error, so the check correctly does not flag it. |

## 4. Post-run observation: factorisation δ_FB/δ_loc = g(a)/g(b)

- Algebra: when δ_loc is reached in the Bain direction,
  [D(a)/(−D(b))] / [h_a/(−h_b)] = (D(a)/h_a)/(D(b)/h_b) = g(a)/g(b). **Correct.**
  g(1/b) = g(b) follows from D and H both scaling by b^{3/2}. **Correct.**
- Numerically on my values: max relative deviation of ratio vs g(a)/g(b) over all finite points is 3.6e-71.
- On the producer's own table: max |r(a,b)·r(12,1)/(r(a,1)·r(12,b)) − 1| = 4.4e-16, so the table is rank one.
  **Confirmed.**
- g on the grid: g(a) is 2.63e-4 at 10.8 and 4.10e-3 at 30, increasing. g(b) is smallest at b = 1 (4.9556e-3),
  increasing to 6.90e-2 at 9.8.
- Wording defect: "H-meta for ALL a > a_c and ALL b ∈ (1/a_h, a_h) is **equivalent** to
  sup g(a) < inf g(b)" holds only under three conditions that are checked on the grid points alone:
  - for all such b, the other four diagonal entries of H_b are > 0, so the minimum in δ_loc is the Bain one;
  - D(b) < 0;
  - H_a is positive definite for all a > a_c.

  It should read "equivalent, given …" or be marked Tier C.

### 4b. Exploratory, not preregistered: the open point of RESULT.md is answered negatively

This is mpmath floating point, not Arb, with cutoff R² = 2 + 330/(πc) so the first shells are always included. At
c = 30 it reproduces g to 10 digits. Modes `largeA` and `crossing` of the same script (4 s and 120 s):

```
c=  30: D/scale=1.385448257   Bain/scale=337.9144049  g=0.00409999762257
c=  40: D/scale=3.005168758   Bain/scale=676.3333685  g=0.00444332469403
c=  60: D/scale=10.33150582   Bain/scale=1691.842615  g=0.00610665893647
c= 100: D/scale=89.74661481   Bain/scale=5077.546231  g=0.0176751940272
c= 200: D/scale=16468.89618   Bain/scale=21444.13516  g=0.767990691116
c= 400: D/scale=542514959.5   Bain/scale=88044.44111  g=6161.83091865
g(1) = 0.00495564391228;  g(a) = g(1) at a* in [48.329468, 48.329544]
a=  40 b=   1: dFB=8.184877311e-62  dloc=9.128600815e-62  ratio=0.89661904 -> H-meta holds
a=  50 b=   1: dFB=5.300110779e-78  dloc=5.163396261e-78  ratio=1.0264776  -> H-meta FAILS
a=  60 b=   1: dFB=3.238530244e-94  dloc=2.628115121e-94  ratio=1.2322635  -> H-meta FAILS
a=  60 b=   3: dFB=6.744439538e-92  dloc=5.593728046e-92  ratio=1.2057146  -> H-meta FAILS
a= 100 b=   9: dFB=3.494659042e-147 dloc=1.784040005e-147 ratio=1.9588457  -> H-meta FAILS
a= 100 b= 9.8: dFB=1.197019654e-145 dloc=4.669785927e-145 ratio=0.25633288 -> H-meta holds
(at every a above: all five h_a > 0 and D(a) > 0, so m.c.c. is still the strict local and FB-global winner at δ = 0)
```

These failures are computed directly as δ_FB versus δ_loc, not through the factorisation.

Mechanism: the large-a behaviour is fixed by the shortest vectors. mcc is isodual with minimal norm
(2√2 + 2)/4 = 1.2071, while T(FCC) = θ_FCC + θ_BCC contains BCC, whose minimal norm is 3·2^{2/3}/4 = 1.1906. So
D(a)/(T_a − 2) grows like e^{πa(1.2071 − 1.1906)}, which is exponential (the table above shows it). h_Bain/(T_a − 2)
grows only polynomially (~a²). Hence g(a) → ∞, and for every fixed b < a_h, H-meta fails once a is large enough.
For a > a*(b) and δ between δ_loc and δ_FB, m.c.c. is a Bain saddle that still beats FCC/BCC. There δ_FB is not the
relevant threshold at all: a Bain-path BCT lattice beats m.c.c. before FCC/BCC do.

This does **not** contradict the preregistered result, whose grid stops at a = 30 (PREREG §6). It does refute the
headline reading "m.c.c. stops being the global winner before it stops being a local minimum" as a property of the
family, as well as the commit title's unqualified "m.c.c. metastable before destabilised". Round 2 (certify g on
intervals plus a large-a tail) should be redesigned: the large-a limit is +∞, not a constant below g(1).

## 5. H-scale (PREREG §6 definition)

I recomputed δ_FB·(T_b(mcc) − 2)/(T_a(mcc) − 2) at all 120 points:
- spread 44532.9 (min 0.0282814 at (10.8, 6), max 1259.45 at (30, 10.7));
- absolute spread 1.71025e45.

The producer's numbers (4.5e4, 0.028, 1259, 1.7e45) are confirmed, and **H-scale is FALSIFIED as stated**
(4.45e4 > 1e3). The explanatory figures in RESULT.md are also correct: D(a)/(T_a − 2) is 1.39e-3 at a = 10.8 and
1.385 at a = 30.

## 6. Notes and defects (none changes the round-1 verdicts at the 120 points)

1. **(Substantive) Extrapolation beyond the grid is false.** See §4b: H-meta fails for a ≳ 48.33 at b = 1, and at
   (60, 3) and (100, 9). The following must be explicitly restricted to the grid a ≤ 30 (as "What this says" already
   does), or corrected:
   - RESULT.md's open point;
   - the remark that g(a) "increases with a";
   - the commit title;
   - any summary wording "metastable before destabilised".

   The finding is Tier C/X: mpmath floating point with a tail bound, not Arb. It is cheap to certify with the
   existing Arb code at, for example, (60, 1).
2. **"Equivalent" in the factorisation remark is conditional** (§4). Either state the three conditions or mark it
   Tier C.
3. C4 is independent of `hess.py` but not of `arbtheta.py` (it uses the same theta). The independent check of theta
   is the present VERIFY (§2).
4. The `delta_FB` string field in `e1_results.json` keeps 8 digits only. Comparisons should use `delta_FB_lo`/`_up`.
   This is cosmetic.
5. LOG.md says the commit was made "~07:14". git records 07:15:37, five seconds before `start.txt` (07:15:42). The
   order is correct; only the approximate time is off. This is cosmetic.
6. My recomputation is high-precision floating point with a rigorous truncation bound, not interval arithmetic. It
   independently confirms the producer's Arb values to ~1e-16. The Arb balls from the producer's run, reproduced
   byte-identically, remain the certified objects for a Tier B decision.

## 7. Resources

All runs used `taskset -c 2,3 nice -n 19`, one job at a time:
- producer re-run: 0.8 s;
- my main runs: 5 × ~150 s;
- `largeA`: 4 s;
- `crossing`: 120 s.

The total is ≈ 15 min. Scratch outputs are in `/mnt/data/xdev-cache/tmp/claude-1000/s/994425728466/scratchpad/f20verify/`
(`verify_{none,bccOnly,swapBCC,noDual,signflip,largeA,crossing}.txt`, `e1_output_rerun.txt`, `e1_results.json`).
Nothing was committed, pushed or tagged.

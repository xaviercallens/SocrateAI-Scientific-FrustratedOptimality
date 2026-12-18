# F20 round 2 — VERIFY (independent verifier)

Verifier: Claude (Opus 5.5), a separate agent that wrote nothing in F20 round 2 (PREREG §7/§7b, `E2/f20_e2.py`,
`E2/f20_e2b.py`, LOG, RESULT are the producer's). Date 2026-12-18. The aim was to refute the producer's report. No
tier is promoted here (AGENTS.md rule 3): tier decisions are Xav's.

## Verdict: **accept_with_notes**

- Provenance is clean. Both tags are on origin. Each script was committed with its protocol before its run. The
  scripts and the F9-H2 dependencies on `main` are byte-identical to the tagged ones.
- `f20_e2b.py` re-run from a fresh clone at `prereg/F20-r2b` gives **identical** stdout (timings aside) and an
  **identical** JSON (`cmp`). Part A of `f20_e2.py` re-run from its frozen definitions, without editing the file,
  gives the same balls as `E2/e2_output.txt`.
- My independent mpmath code (70 digits, explicit dual bases, no producer import) agrees everywhere:
  - Part A and C1: 7/7 values inside the producer's balls, relative deviation ≤ 3.6e-10, all verdicts the same.
  - B1: my a*(b) lies inside all 7 producer brackets.
  - C3: reproduced to the producer's printed digits, by the closed form and by an independent finite difference.
  - B2: the producer's 0.5-grid counts are reproduced exactly for all 7 values of b. A 20× finer grid shows one sign
    change per b, next to the bracket.
- Notes: one substantive scope gap in how B2 is read (N1), one timestamp error in §7b (N2), and a few overclaims in
  wording (N3-N5). None changes a number or a verdict.

## 1. Provenance (check 1)

Commands from `S = /mnt/data/xdev-cache/tmp/claude-1000/s/994425728466/scratchpad/f20verify2`:

```
git clone https://github.com/xaviercallens/SocrateAI-Scientific-FrustratedOptimality S/clone
git ls-remote --tags origin | grep F20   -> prereg/F20 4aba922, prereg/F20-r2 b858d0d, prereg/F20-r2b 24068b5
git show --stat prereg/F20-r2   -> b858d0d (09:49:11): f20_e2.py (new), PREREG.md (+36 = §7), LOG.md, SHA256SUMS
git show --stat prereg/F20-r2b  -> 24068b5 (10:20:41): f20_e2b.py (new), PREREG.md (+20 = §7b), e2_output.txt,
                                   e2_time.txt, CMD.txt, start.txt, LOG.md, SHA256SUMS
sha256 (first 16 hex) at prereg/F20-r2 / prereg/F20-r2b / main / local:
  E2/f20_e2.py   7b2a2f6d1f473d87 (all four)        E2/f20_e2b.py  d760691c46ffae0a (r2b, main, local)
  F9 H2/arbtheta.py 60d5a929438ea583, H2/hess.py ce07383062c14a99 (identical at prereg/F20, -r2, -r2b, main)
grep F20 SHA256SUMS | sha256sum -c   -> 22/22 OK
diff -r clone/experiments/F20_mcc_robustness local (excluding __pycache__)   -> identical
```

Timeline (git reflog of the local repo and file mtimes):

| time (CET) | event |
|---|---|
| 09:48:42 | `f20_e2.py` last modified |
| 09:49:11 | commit b858d0d (tag prereg/F20-r2) |
| 09:49:16 | `E2/start.txt` — E2 run starts |
| 10:19:16 | `e2_time.txt`: timeout (rc 124, 1800 s) |
| 10:20:23 | `f20_e2b.py` last modified |
| 10:20:41 | commit 24068b5 (tag prereg/F20-r2b); `CMD_e2b.txt` 10:20:41.379, `start_e2b.txt` 10:20:41.389 |
| 10:21:04 | E2b output written |
| 10:21:29 | result commit ab0a086 |

- §7 and `f20_e2.py` were frozen 5 s before the E2 run. §7b and `f20_e2b.py` were frozen in the same second as
  `start_e2b.txt`. `CMD_e2b.txt` is not in the tagged commit, so commit then run is the consistent order. That
  ordering is all the repository can show. Whether `f20_e2b.py` was run before the tag cannot be checked from the
  repository; the LOG reports no such run.
- **The timeout and the withdrawal are reported honestly.** LOG, §7b and RESULT all say that the §7 run timed out
  inside the first Part B cover and that C3 did not run. The §7 Part B claim is "withdrawn, not reported as failed or
  held", which is the correct status. It is not dressed up as a success, and it is not read as a failure of the
  hypothesis. Part A comes from the timed-out run. §7 allowed this, since completed parts are reported. The run wrote
  no JSON, so Part A exists only as stdout, and I re-ran it (§2).
- **§7b weakens the claim**, and the weakening is mostly disclosed:
  - Uniqueness of the crossing on the continuum [10.8, 200] becomes existence in a bracket (B1) plus a sign pattern
    on a 0.5 grid (B2). The falsifier "R ≥ 1 anywhere left of the bracket" becomes "more than one sign change on the
    grid".
  - RESULT says "No uniqueness claim" and "Uniqueness of the crossing between grid points" under "does not say".
  - **Not stated in RESULT round 2:** §7 also announced a side product, H_a positive definite on all of [10.8, 200].
    That side product is dropped too, since §7b only certifies PD on the 7 brackets. RESULT should say so in one line.

## 2. Re-runs of the producer's scripts (check 2)

```
cd S/clone && git checkout prereg/F20-r2b          (HEAD 24068b5342cb…)
flock /mnt/data/xdev-cache/leech-olean/lean.lock taskset -c 2,3 nice -n 19 timeout 1800 \
  /mnt/data/xdev-cache/venv-arb/bin/python3 -I S/clone/experiments/F20_mcc_robustness/E2/f20_e2b.py S/e2b_results.json > S/e2b_output.txt
rc = 0, elapsed 20.2 s
diff (stdout without "[Ns]" / "total elapsed") vs E2/e2b_output.txt  -> identical
cmp S/e2b_results.json E2/e2b_results.json                         -> identical
```

Part A of `f20_e2.py` (not re-run in full: by design it times out): `S/tools/partA.py` exec's the source of the
tagged `f20_e2.py` up to `res = {`, as `f20_e2b.py` does, and then evaluates `PART_A`. The file is not edited. The
output equals `E2/e2_output.txt` ball for ball, for example (50,1) `[1.026477634 +/- 1.93e-10]` and (100,9.8)
`[0.2563328753 +/- 3.16e-11]`, with "H_a PD & D(a)>0" True at all 6 points.

Environment: python-flint 0.9.0, mpmath 1.4.1 (`venv-arb`).

## 3. Independent recomputation (check 3, 4)

Script: `experiments/F20_mcc_robustness/verify/f20_verify_r2.py` (sha256 `5a1b208c…47d0`). It does not import
`arbtheta.py`, `hess.py` or the E2 scripts, and it does not reuse the round-1 verifier code (fresh implementation).

```
cd experiments/F20_mcc_robustness
taskset -c 2,3 nice -n 19 /mnt/data/xdev-cache/venv-arb/bin/python3 -I verify/f20_verify_r2.py E2/e2b_results.json [mutant]
```

Run time: 44 s per mode. Total verifier compute is about 5 min, one job at a time.

Method:
- **Lattices and duals.** Explicit Cartesian bases with det = 1 checked. The duals come from B^{-T}, so isoduality of
  m.c.c. and FCC* = BCC are not assumed. The producer's `D` does assume them: it writes θ_FCC + θ_BCC − 2θ_mcc. So the
  two codes are independent on this point too.
- **Shells.** Lattice vectors are enumerated in a provably sufficient index box and grouped into shells. At scale c,
  all shells with q ≤ 2 + 330/(πc) are kept.
- **Hessian.** The diagonal Hessian entries at m.c.c. come from the closed form Σ e^{-πcq}[(2πc xᵀEx)² − 4πc xᵀE²x]
  over L and L* (with −E on L*), for all 5 orthonormal directions.
- **Tail bound.** I use the round-1 tail bound. Divided by min(|D|, |h_Bain|), it is ≤ 1.1e-133 at c = 1, 11, 60
  and 200.
- **Notation.** g(c) = D(c)/h_Bain(c). Where D(b) < 0 and h_b < 0, R(a, b) = g(a)/g(b).

Squared minimal norms (covolume 1), computed: FCC 1.259921, FCC* = BCC 1.1905508, mcc = mcc* 1.2071068.

**b data.** For all 7 values of b, D(b) < 0. In every case Bain is the only negative diagonal entry; the other four
are > 0. Hence δ_loc = h_a/(−h_b) is the right minimum.

**C1 and Part A** (producer = ball midpoint printed in `E2/e2_output.txt`):

| (a, b) | R (verifier) | producer | rel. dev | verdict (both) |
|---|---|---|---|---|
| (30, 1) C1 | 0.827339029022298 | 0.827339029022298 | 5.4e-17 | R < 1 |
| (50, 1) | 1.026477634192 | 1.026477634 ± 1.9e-10 | 1.9e-10 | R ≥ 1 |
| (60, 1) | 1.232263464559 | 1.232263465 ± 4.4e-10 | 3.6e-10 | R ≥ 1 |
| (60, 3) | 1.205714593607 | 1.205714594 ± 3.9e-10 | 3.3e-10 | R ≥ 1 |
| (100, 9) | 1.958845671950 | 1.958845672 ± 5.0e-11 | 2.5e-11 | R ≥ 1 |
| (40, 1) | 0.896619041375 | 0.8966190414 ± 2.5e-11 | 2.8e-11 | R < 1 |
| (100, 9.8) | 0.256332875331 | 0.2563328753 ± 3.2e-11 | 1.2e-10 | R < 1 |

All 7 verifier values lie inside the producer's Arb balls. At all 7 points, all five diagonal entries of H_a are > 0
and D(a) > 0.

**Crossover a*(b)** (my bisection of R = 1 on [30, 200] to 1e-12):

| b | a* (verifier) | producer bracket | inside |
|---|---|---|---|
| 1 | 48.329538344 | [48.329487, 48.329568] | yes |
| 2 | 49.228280089 | [49.228225, 49.228306] | yes |
| 3 | 49.727600951 | [49.727569, 49.727650] | yes |
| 6 | 53.968591020 | [53.968587, 53.968668] | yes (4.1e-6 from a_lo) |
| 9 | 76.743407814 | [76.743369, 76.743450] | yes |
| 9.5 | 95.470110158 | [95.470061, 95.470142] | yes |
| 9.8 | 139.339896979 | [139.339852, 139.339933] | yes |

a*(1) also lies in the round-1 verifier's mpmath bracket [48.329468, 48.329544].

**C3 at (60, 1).**

| quantity | verifier | producer | rel. dev |
|---|---|---|---|
| δ_loc | 2.62811512052e-94 | 2.628115121e-94 | 1.8e-10 |
| δ_FB | 3.23853024367e-94 | 3.238530244e-94 | 1.0e-10 |
| Bain second derivative, closed form | −4.792409474e-96 | −4.7924095e-96 | 5.5e-9 |
| Bain second derivative, finite difference | −4.792409474e-96 | (same as above) | — |
| D_total | 2.374947483e-98 | 2.3749475e-98 | 7.0e-9 |

- The finite difference uses deformed lattice sums, h = 1e-20, at 110 digits.
- The relative deviations are at the level of the producer's printed digits.
- Both signs agree: the Bain second derivative is < 0 and D_total > 0.

**a = 200** (all five diagonal entries > 0, so H_a is PD there):

| quantity | value |
|---|---|
| D(200) | 1.0745e-324 |
| Bain | 1.3991e-324 |
| x²−y² = xy | 1.2820e-323 |
| xz = yz | 3.6355e-323 |

**Finer grid (check 4)**, a = 11 + 0.05k, k = 0..3780 (20× finer than B2), mpmath, Tier X:
- At all 3781 points, H_a has all 5 diagonal entries > 0 and D(a) > 0.
- **g(a) is strictly increasing at every step.** So R − 1 has exactly one sign change along this grid for every b.
- The changes are at 48.35, 49.25, 49.75, 54.0, 76.75, 95.5 and 139.35, each the grid step containing the bracket.
- The 0.5 sub-grid reproduces the producer's B2 counts exactly for all 7 b. For example, b = 1 gives 75/304 and
  b = 9.8 gives 257/122.

This supports H-cross′ and the single crossing beyond the producer's 0.5 spacing. It is still not a proof of
uniqueness between points.

## 4. Mutants (check 5)

The same script was run with deliberate errors. A mutant is caught if the script's list of FAILED CHECKS is not
empty.

| mutant | error | result |
|---|---|---|
| `noDual` | T = 2θ_L (dual sum dropped) | **caught**: 37 checks fail (Part A 7/7, a* 7/7, C3, B2 counts, PD at 200); R(50,1) = −0.179 |
| `x2y2AsBain` | the x²−y² entry used for h_a instead of Bain | **caught**: 25 checks fail; a*(1) = 128.66 instead of 48.33 |
| `normMismatch` | Bain direction not normalised by 1/√6 for a only (h_a × 6) | **caught**: 25 checks fail |
| `swapBCC` | T(BCC) instead of T(FCC) in D: **not an error** (T(BCC) = T(FCC) for a self-dual energy) | correctly **not** caught: 0 checks fail |

The `noDual` mutant is instructive for N1. With that error, R is negative at every Part A point, so a count of
"R < 1" signs alone would report H-meta as holding there.

## 5. Notes

**N1 (substantive, about scope).** B2 certifies only the sign of R − 1. It does **not** certify h_a > 0 and
D(a) > 0 at the grid points. `f20_e2b.py` discards the `d, Da` returned by `R`.

The reading "for a below a*(b) (certified … on the B2 points) … metastable window" needs those two signs:
- R < 1 is also true when R < 0. That happens when h_a < 0 or D(a) < 0, and the `noDual` mutant shows it.
- m.c.c. is a strict local minimiser only if H_a is PD.

For a in (30, a*(b)), these signs are Arb-certified only at the Part A points and on the B1 brackets. On [10.8, 30]
they are covered by round 1 and Theorem C. My mpmath check (§3) finds them true at all 3781 fine-grid points, so
nothing is numerically wrong. Still, "certified" in that bullet overreaches as written. Two fixes are possible:
- reword to "sign of R − 1 certified at the B2 points; PD of H_a and D(a) > 0 there checked in floating point by the
  verifier", or
- add the Arb check. It costs nothing: `R` already returns them. Any re-run would need a new dated addendum.

The same applies to the bullet "for a above a*(b)": m.c.c. becoming a saddle *at* δ_loc > 0 needs h_a > 0.

**N2 (timestamp).** The §7b heading says "2026-12-18 ~10:25 CET", but the commit that contains it is 10:20:41, and
`f20_e2b.py` was last modified at 10:20:23. So the addendum and its script were written within about 85 s after the
10:19:16 timeout, or partly during the run. That is not forbidden, but the "~10:25" should be corrected (≤ 10:20:41).

**N3 (C3 wording).** C3 encloses the *finite-difference quotient* in Arb, not the second derivative itself. The
truncation error O(h²) at h = 1e-25 is negligible, and my closed form agrees. Also, C3 follows logically from
δ_loc < δ < δ_FB, so it is a consistency check of an independent code path, not an extra fact. "Certified Bain saddle"
in RESULT should read "Bain second derivative < 0 (finite difference, consistent with δ > δ_loc)".

**N4 (overclaims in "What this says").**
- *"the destabilisation is local (towards a Bain-path BCT lattice), not a jump to FCC/BCC"*. What is established is
  this: for δ ∈ (δ_loc, δ_FB), Bain-deformed lattices near m.c.c. (BCT) have lower energy than m.c.c., which still
  beats FCC/BCC. Where the energy actually goes (which lattice is the global minimiser) is not computed.
- Likewise, *"above a*(b) a BCT lattice wins first"* in "does not say" should read "a BCT lattice near m.c.c. beats
  m.c.c., FCC and BCC first". "Wins" suggests a global statement.
- *"a*(b) … blows up as b → a_h"* is an extrapolation. It comes from 7 values of b and from h_b → 0, which assumes g is
  unbounded. That was only seen in floating point (round-1 VERIFY §4b). It should be marked Tier C/X.
- *"metastable window"* is acceptable in the lattice-only sense, subject to N1.

**N5 (mechanism).** RESULT's "shortest vectors: BCC 1.1906 < m.c.c. 1.2071" are **squared** norms at covolume 1 (my
computation: BCC 1.1905508, mcc 1.2071068, FCC 1.259921). It should say "squared". The mechanism is fitted to the
data and is correctly flagged as not certified. The strictly increasing g(a) on the fine grid is consistent with it.

**N6.** "The verifier's floating-point values are confirmed to all printed digits": correct (§3 table).

## 6. What this verification supports

These are Tier B candidates, for Xav to decide:
- Part A: H-meta fails at (50,1), (60,1), (60,3), (100,9), with H_a PD and D(a) > 0 there.
- B1: a zero of R − 1 lies in each of the 7 brackets, with H_a PD and D(a) > 0 on each bracket.
- B2: the certified sign pattern of R − 1 on the 0.5 grid, with one sign change per b.

These are not supported as certified:
- uniqueness of the crossing between grid points (Tier X support: g increasing on the 0.05 grid);
- PD of H_a and D(a) > 0 at the B2 points with a > 30 (Tier X only, N1);
- anything about the global minimiser.

## Addendum 7c (verification of PREREG §7c, `E2/f20_e2c.py`, tag `prereg/F20-r2c`)

**Verdict: accept_with_notes.** H-grid is reproduced bit for bit from a fresh clone and confirmed independently at
all 379 points. This closes note N1 at the B2 grid points. One wording note remains (7c-N1).

**Provenance.**

```
git ls-remote --tags origin | grep F20-r2c   -> 74bfa66e0650c12de38439e716581cd2ba4d7341
git show --stat prereg/F20-r2c               -> 74bfa66 (11:03:00): E2/f20_e2c.py (new, 25 lines), PREREG.md (+9 = §7c), SHA256SUMS
reflog: 74bfa66 11:03:00, result commit 47074b7 11:03:13
mtimes: f20_e2c.py 11:02:59.09, CMD_e2c.txt 11:03:00.465, start_e2c.txt 11:03:00.464 (2026-12-18T11:03:00+01:00), e2c_output.txt 11:03:03.46
sha256 (16 hex) f20_e2c.py at tag / origin/main / local: 8cd164bd724a0f1b (all three); f20_e2.py unchanged (7b2a2f6d1f473d87)
F9_frontier/H2 unchanged between prereg/F20-r2b and prereg/F20-r2c; grep F20 SHA256SUMS | sha256sum -c -> all OK
```

- The tag commit is in the same clock second as `start_e2c.txt` (11:03:00, start at .464).
- `CMD_e2c.txt` is not in the tagged commit, so the order is the same as for E2b: commit, then run.
- As before, a run before the tag cannot be excluded from the repository. The script was last saved 1 s before the
  commit.
- §7c fixes the hypothesis, the falsifier (one point certified ≤ 0, or undecided, counts as a failure) and a 10-min
  budget before the run. The heading gives no clock time; the commit time (11:03:00) is the reference.
- The script only exec's the frozen `f20_e2.py` definitions (`diag`) and `arbtheta.D` / `theta_m1`. It makes no new
  modelling choices.

**Re-run** from a fresh clone at `prereg/F20-r2c` (checked out at 74bfa66):

```
flock /mnt/data/xdev-cache/leech-olean/lean.lock taskset -c 2,3 nice -n 19 timeout 600 \
  /mnt/data/xdev-cache/venv-arb/bin/python3 -I S/clone/experiments/F20_mcc_robustness/E2/f20_e2c.py S/e2c_results.json > S/e2c_output.txt
rc = 0, elapsed 3.0 s
diff (without "elapsed") vs E2/e2c_output.txt -> identical;  cmp S/e2c_results.json E2/e2c_results.json -> identical
```

The result is `{"points": 379, "failed": [], "min_diag_over_scale": 6.5366520987796735, "ok": true}`.

**Independent check.** `S/tools/check7c.py` exec's the definitions of my own `verify/f20_verify_r2.py` (mpmath,
70 digits, explicit dual bases). It evaluates all five diagonal entries and D at the same 379 points, all normalised
by T_a(mcc) − 2. Here T − 2 is computed from the explicit m.c.c. and m.c.c.* sums. The producer uses
2·(θ_mcc − 1), which assumes isoduality; the two agree. Run time 26 s.

| a | D/(T−2) | Bain/(T−2) | (x²−y²) = xy | xz = yz |
|---|---|---|---|---|
| 11 | 0.006528335 | **6.536652099** | 548.918 | 1629.24 |
| 30.5 | 1.447750564 | 352.154 | 4455.09 | 12820.6 |
| 48.5 | 5.230659838 | 1052.75 | 11392.4 | 32572.0 |
| 100 | 89.74661481 | 5077.55 | 48903.7 | 139041 |
| 139.5 | 707.0766976 | 10193.4 | 95412.7 | 270873 |
| 200 | 16468.89618 | 21444.1 | 196504 | 557237 |

- At all 379 points, all five entries are > 0 and D(a) > 0. Over the grid, min diag/(T−2) is 6.53665209878, at
  a = 11, on the Bain entry. It agrees with the producer's 6.5366520988, an Arb lower bound, to about 1e-11.
- The positivity margins are large: the smallest relative quantity is D/(T−2) = 6.5e-3 at a = 11, against Arb radii of
  about 1e-10 relative.
- The check catches a plausible error. The `noDual` mutant of §4 already fails "PD at 200", so a missing dual sum
  would not pass this check.

**Logic.** With H_a PD and D(a) > 0 certified at the grid points, and D(b) < 0 and h_b < 0 certified (with Bain the only
negative entry), R > 0 at every B2 point. So the certified sign of R − 1 now means δ_FB < δ_loc (window) or
δ_FB > δ_loc (Bain entry negative first) at those points. PD of the full Hessian also uses Lemma H (off-diagonal
entries vanish at m.c.c. by symmetry), as everywhere in F20. The addendum's claim is correct at the B2 points and,
as stated, nowhere between them.

**7c-N1 (wording, stale text).** RESULT round 2, "What this says", first bullet still reads "At the B2 points with
a > 30 … the window is floating-point evidence …, not certified". The "Addendum 7c" section now supersedes that,
which leaves two contradictory sentences in the same file. Add a forward pointer, e.g. "(superseded at the B2 points
by Addendum 7c)", or update the bullet. The "Addendum 7c" section itself does not overclaim:
- it limits the certification to the grid points;
- it says nothing between points and nothing about the global minimiser;
- its two statements (window below a*(b), Bain entry negative first above it) are exactly what the certified signs
  give.

Commands and outputs: `S = /mnt/data/xdev-cache/tmp/claude-1000/s/994425728466/scratchpad/f20verify2`
(`e2c_output.txt`, `e2c_results.json`, `check7c.txt`, `tools/check7c.py`). Total compute for this addendum: under 1 min.

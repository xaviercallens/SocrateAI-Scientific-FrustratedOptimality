# F18 VERIFY: independent verification of E1–E4 (round 1)

Verifier: Claude (Opus 5.5), independent of the producer. I wrote none of PREREG, ADDENDUM, E1–E4, RESULT, and none of
`pilot/`. Date: 2026-12-18. Repo state checked: `origin/main` = `e3e982c`; the F18 run commit is `d640952`.
No tier is promoted here (AGENTS.md rule 3). No push, commit or tag was made.

## Verdict: **accept_with_notes**

- **M1 = 0 and M2 = all (H3 3/3, H4(b) both lists): reproduced.** A fresh clone at `d640952` gives the same E1/E2/E3
  outputs (identical apart from timings; the result JSONs are identical to the producer's). My own code agrees with
  the producer's verdicts on every set: 12 231 H1 sets, 5 067 H2 classes, 5 063 2D sets, including the D values and
  the 2D quotients.
- **M3 = 0 (E4): the negative is reproduced and correctly reported as "success criterion not met".** RESULT's wording
  of what was searched needs correcting (notes N3, N4). E4 can only say that no zero was detected. It does not show
  that the box has no zeros. I add one result of my own: there is a zero-free half-plane Re s ≥ 1.1733 (note N4), so
  the σ = 1.3 scan line, and the part 1.1733 ≤ σ ≤ 1.5 of the preregistered box, could never contain a zero.
- Two procedural deviations are not disclosed in ADDENDUM (N1, N2). Neither changes a number.

## 1. Provenance

| Check | Result |
|---|---|
| tag `prereg/F18` on origin | yes: `refs/tags/prereg/F18` → `e620d90` (2026-12-17 13:56 CET) |
| PREREG.md unchanged since tag | yes: `git diff prereg/F18 HEAD -- PREREG.md` empty |
| SHA-256 of the 8 script/output files vs LOG.md | all 8 match |
| scripts committed before the runs | **no**: scripts, outputs, LOG, ADDENDUM and RESULT all arrive in one commit `d640952`, made after the runs (authored 00:24, committed 06:46 on 12-18). The runs used uncommitted working-tree files. LOG.md does not claim otherwise. My identical re-run from the committed scripts (§2) makes this harmless here. See N2. |
| run log | `/mnt/data/xdev-cache/f18/run_all.log` matches LOG.md line for line; `run_rest.sh` uses flock + taskset + nice + `-I` + `timeout 1800` |
| run window | **E2–E4 ran 23:38–00:03**, outside the 07:00–22:00 window of PREREG §5. Not in ADDENDUM (N1). |
| coverage vs PREREG | H1 q ≤ 200 (12 231 sets (q, r)), H2 q ≤ 16 (5 067 classes), H3 the 3 sets, E3 every ideal with 2 ≤ N(μ) ≤ 25 in both rings (12 norms in ℤ[i], 10 in ℤ[ω], 19 + 14 ideals), \|R\| ∈ {2,3} plus \|R\| = 4 for N ≤ 13. All as preregistered. |
| deviations vs PREREG definitions | H2 reduced up to translation and reflection (ADDENDUM 3). This is legitimate because δ_R is invariant under both. I checked that the class sets equal mine, and that the counts equal (binary bracelets − 2) from Burnside for every q ≤ 16. 2D: no reduction, all subsets (ADDENDUM 5). E2 sample as preregistered (`Random(18)`, sorted, 200 of 4 753). E4: 4 σ-lines, not a 2D grid; disclosed in ADDENDUM 6. |

## 2. Re-run from a fresh clone (exact CMD.txt commands, outputs redirected to my scratch)

```
git clone https://github.com/xaviercallens/SocrateAI-Scientific-FrustratedOptimality clone && git -C clone checkout d640952
flock /mnt/data/xdev-cache/leech-olean/lean.lock taskset -c 2,3 nice -n 19 /usr/bin/time -f "elapsed %e s" timeout 1800 \
  /mnt/data/xdev-cache/venv-arb/bin/python3 -I clone/.../E1/e1_sw_membership.py 200 16 $S/out/e1_results.json
  ... E2/e2_bruteforce.py $S/out/e1_results.json $S/out/e2_results.json
  ... E3/e3_twod.py 25 $S/out/e3_results.json
```
(python-flint 0.9.0, scratch `S=/mnt/data/xdev-cache/tmp/claude-1000/s/994425728466/scratchpad/f18verify`.)

| | producer elapsed | mine | stdout diff (timings masked) | result JSON (minus `elapsed_s`) |
|---|---|---|---|---|
| E1 | 56.65 s | 58.91 s | identical | identical |
| E2 | 35.09 s | 35.37 s | identical | identical |
| E3 | 38.78 s | 37.93 s | identical | identical |
| E4 reduced (`… 260 120`, no edit needed: TMAX and budget are argv) | — | 19.75 s | `scan t = 250, zeros found 0, certified 0, 19s` (producer: same line at 20 s) | — |

The full 23-min E4 was not re-run, as instructed.

## 3. Independent recomputation (my code, nothing imported from the producer): `verify/`

### 3.1 1D (`verify/v1d.py`, pure Python, Fractions; output `verify/v1d_output.txt`, 21.5 s)

I test SW membership by a different route from the producer's linear algebra over ℚ(ζ_e). Lemma (my proof, sketched
here for a second reader): let ψ be primitive of conductor f | q and let ψ̃_Q be ψ induced to modulus Q. Then
E_{q,ψ} = span{ [gcd(n,q) = d] ψ̃_{q/d}(n/d) : d | q/f }.
Proof: [gcd(m,Q)=1]ψ(m) = Σ_{e|Q, (e,f)=1} μ(e)ψ(e)ψ(m/e)[e|m]. With m = n/d and ef | q/d, each term lies in the SW
span. The τ(q/f) new functions have disjoint supports, so the two spans have the same dimension.
Membership of a rational a therefore splits by blocks d | q. On (ℤ/(q/d))^×, m ↦ a(dm) must be 0 or c·(real
character), and all nonzero blocks must come from the same primitive ψ. The code computes each block's character and
its conductor.

| Item | Producer | Mine |
|---|---|---|
| H1, q ≤ 200, all r prime to q (12 231 sets) | Euler ⇔ (q,r) ∈ {(2,1),(3,1),(3,2),(4,1),(4,3),(6,1),(6,5)} | same list, all with ψ = 1; 0 mismatches (verdict and D) |
| H2 class counts q = 2..16 | 1,2,4,6,11,16,28,44,76,124,222,378,685,1222,2248 | same; = bracelets(q) − 2; same class sets |
| H2 verdicts, D | 314 Euler-type classes | 0 mismatches; SW vs Π1: 0 disagreements; Euler with ψ ≠ 1: 0 |
| H3 q = 7, {0,1,3} | D = 2/3 + (4/3)·7^{-s} | difference set (λ = 1); D = {1: 2/3, 7: 4/3} = PREREG (2/3)(1 + 2·7^{-s}) |
| H3 q = 13, {0,1,3,9} | D = 1/2 + (3/2)·13^{-s} | same = PREREG ½(1 + 3·13^{-s}) |
| H3 q = 21, {0,1,4,14,16} | D = 2/5 + (8/5)·21^{-s} | same = PREREG (2/5)(1 + 4·21^{-s}) |
| brute force (points of P listed explicitly, c = a/ζ by recursion) | E2: 315 Euler + 200 sampled | my own sample of 120 classes (seed 20261218), n ≤ 600: 0 disagreements; the three H3 sets to n ≤ 1000: c = D exactly, 0 off-divisor terms |
| H0 q = 5 corrected formula | holds n ≤ 2000 (E2) | holds n ≤ 600 (explicit points) |

### 3.2 2D (`verify/v2d.py`, pure Python, exact; output `verify/v2d_output.txt`, 26.9 s)

Implementation choices that differ from the producer's:
- residue key (z·μ̄) mod N(μ);
- ideal (y) + (μ) identified by the submodule O·y of O/μ, not by a Euclidean gcd;
- units of O/μ found by searching for inverses;
- ideals enumerated as sets of associates;
- quotient computed through the Dirichlet inverse of s_O, not by long division.

| Item | Producer | Mine |
|---|---|---|
| ideals 2 ≤ N(μ) ≤ 25 | ℤ[i] norms 2,4,5,8,9,10,13,16,17,18,20,25 (19 ideals); ℤ[ω] 3,4,7,9,12,13,16,19,21,25 (14) | same norms and ideals |
| sets | 5 063 | 5 063, every one matched to a producer record |
| Π2 vs criterion (ii) | 0 disagreements | 0 disagreements |
| Π2 and (ii) verdicts vs producer | — | 0 mismatches |
| quotient c(n) on divisors of N(μ) vs producer | — | 0 mismatches (exact Fractions) |
| H4(b) ℤ[i] Π2′ norms | {2,4,5,8,10} | {2,4,5,8,10}; two-point criterion (ii) agrees ideal by ideal |
| H4(b) ℤ[ω] Π2′ norms | {3,4,7,9,12} | {3,4,7,9,12}; same |

Per-ideal counts (Π2-true sets) agree on every line, e.g. ℤ[i] N = 9: 16/92, N = 18: 1/153; ℤ[ω] N = 25: 0/300.

### 3.3 E4 (`verify/v4.py`; output `verify/v4_output.txt`, 21.7 s)

**Point values.** mpmath 1.4.1 (`zeta`, `dirichlet` with the table [0,1,−1,−1,1]; no python-flint) and Arb at 128 bits
(my own F). I evaluated at the four line minima reported in `e4_output.txt`:

| (σ, t) | producer (53-bit) | mpmath | Arb 128 bits |
|---|---|---|---|
| (1.01, 822.5) | 0.09747176022461776 | 0.0974717602245973 | 0.0974717602245972744… |
| (1.05, 1379.6) | 0.16277812087802507 | 0.162778120878072 | 0.1627781208780716… |
| (1.15, 1379.6) | 0.273623672999753 | 0.27362367299979 | 0.2736236729997900… |
| (1.3, 1379.7) | 0.4213759934227311 | 0.421375993422766 | 0.4213759934227655… |

Relative differences are ≤ 3·10⁻¹³, consistent with a 53-bit scan. The character `dirichlet_char(5,4)` is the
Legendre symbol: the exponent table is [None,0,2,2,0], and L(2,χ) agrees with mpmath to 30 digits. On σ = 1.01 the
minimum near t = 822.5 at step 0.01 is 0.0971 at t = 822.51. That is far from 0, so the 0.1 step was not hiding a
zero there.

**Is "not found" a claim of absence? No.** Here is what the E4 code actually does:
- It evaluates |F| at 53 bits (`Fc`, midpoint only) on 4 lines σ ∈ {1.01, 1.05, 1.15, 1.3}, with t step 0.1.
- Newton runs only from a local minimum in t on a line, and a root is kept only if |F| < 1e−10.
- The Arb argument-principle certificate (`certify`) is called only on Newton roots, and none was found, so in this
  run it was **never executed**.
- Nothing bounds |F| between the lines or in 1 < σ < 1.01. No zero count of the box is computed.

So E4 shows only "no zero detected by this heuristic scan". Its code reads correctly:
- the segment-ball test plus the sum of principal args is a sound winding count (a box image excluding 0 spans an
  angle below π);
- the left edge > 1 is checked;
- it uses `acb.zeta` and `acb.dirichlet_l` with no truncation.
None of this was exercised, however.

**Zero-free half-plane (new, verifier's own; tier C until checked by someone else).** For Re s > 1,
L/ζ = (1 − 5^{-s}) Π_{p≡±2 (5)} (1 − p^{-s})/(1 + p^{-s}), because the split primes cancel. Hence
F = 0 ⇔ G·(1 − w)/(1 + 3w) = −1, where w = 5^{-s}.
- Every factor has positive real part, so the total argument Θ is a sum of principal arguments, and a zero needs
  |Θ| ≥ π.
- Each inert factor contributes at most arcsin(2p^{-σ}/(1+p^{-2σ})), and the 5-part at most arcsin(5^{-σ}) + arcsin(3·5^{-σ}).
- I summed over inert p ≤ 10⁷ in floats with a 10⁻⁹ margin. The tail is bounded by all integers n > 10⁷ with
  n ≡ 2, 3 (mod 5), which is elementary and needs no prime-counting input.

Result: A(1.3) ≤ 2.286, A(1.2) ≤ 2.867 < π, and the bound holds for every σ ≥ **1.17325**. So **F has no zero
with Re s ≥ 1.1733, at any height**. This is floating point with a margin, not Arb; a reader should re-check it.
The bound does not decide σ = 1.15 (partial sum 3.005, crude tail ≤ 0.475). A PNT-size tail (~0.04) would exclude
it too; that part is heuristic. Consequences:
1. The σ = 1.3 line (about a quarter of the E4 budget) could not have produced a zero, and σ = 1.15 very probably
   could not either.
2. The preregistered box 1 < σ ≤ 1.5 is zero-free in 1.1733 ≤ σ ≤ 1.5.
3. Zeros guaranteed by SW Th. 4 sit in 1 < σ < 1.1733. A zero needs the phases of 2^{-it}, 3^{-it}, 5^{-it},
   7^{-it}, … to line up closely (heuristic, tier C). A blind scan to t = 5000 is therefore expected to come back
   empty; a follow-up should pick t by a Diophantine (Kronecker) choice.

## 4. Mutants (`verify/mutants.py`; output `verify/mutants_output.txt`): 6/6 caught

| Mutant | Planted error | Caught by |
|---|---|---|
| M1 | one producer H2 verdict flipped (q = 12) | v1d verdict comparison: 1 mismatch |
| M2 | H3 q = 13 D set to the "review-style" ½(1 + 13^{-s}) | own D = {1: 1/2, 13: 3/2} ≠ planted |
| M3 | brute force without the average over the k cosets | 3/3 sets flagged (off-divisor c ≠ 0 vs SW verdict) |
| M4 | 2D g without the unit average | Π2 vs (ii): 15 of 21 sets disagree (ℤ[ω], N = 7) |
| M5 | wrong character mod 5 in F (complex χ) | \|F\|(1.01, 822.5) = 0.486 vs 0.0975 (mpmath, Legendre) |
| M6 | the pre-run E3 bug of ADDENDUM 1 (Π2′ always false) | 13 ideals disagree with the H4(b) lists |

## 5. Notes (wording or procedure; no number changes)

- **N1 (undisclosed deviation).** PREREG §5 says runs happen "between 07:00 and 22:00". E2, E3 and E4 ran from 23:38
  to 00:03. ADDENDUM 7 discusses the budget and the lock but not the window. Add one line to ADDENDUM.
- **N2 (provenance).** Scripts were not committed before the runs, and LOG.md gives hashes only after the fact.
  Harmless here: the committed scripts reproduce the outputs exactly. For future runs, commit the scripts before
  launching.
- **N3 (E4 wording, overclaim).** RESULT says "not found in 1 < σ ≤ 1.3, 0 ≤ t ≤ 3439.4". It should say: "no zero
  detected by a 53-bit scan of the four lines σ = 1.01, 1.05, 1.15, 1.3 (t step 0.1, Newton from local minima) up to
  t = 3439.4; this is not a statement that the region has no zeros; 1 < σ < 1.01 and the strips between the lines
  were not searched." RESULT's "What this does and does not establish" says E4 "uses Arb interval arithmetic". In
  this run the Arb step never ran and nothing about E4 is certified; say so.
- **N4 (E4 design, for the next round).** See §3.3: Re s ≥ 1.1733 is zero-free, so the upper part of the box and the
  σ = 1.3 line are vacuous. Not a producer error: the PREREG box was fixed before any of this was known.
- **N5 (misattributions in RESULT).**
  - "PREREG §5 E4 and §9 … fix the budget, not the box": §9 says nothing about budgets, and §5 fixes both the box
    (t ≤ 5000) and the 30-min budget.
  - The quoted line `H0 q=5 corrected formula holds for n <= 2000: True` comes from E2, not from "E1's embedded
    controls". E1 checks n = 1..5, which is a complete check by 5-periodicity.
  - "finite-field arithmetic" is not used anywhere: E1 is ℚ/ℤ linear algebra.
- **N6 (mathematical remark, finding).** δ_R(0) = k > 0 for every configuration. So the block n ≡ 0 (mod q)
  (d = q, modulus 1) is nonzero, and by the block lemma of §3.1 only ψ = 1 can occur. L2 therefore holds for every
  configuration without using a ≥ 0, and "Euler type ⇔ Π1" (L1) follows block by block. H1/H2 are then a test of the
  code rather than of an open mathematical question. That is not a defect, but RESULT should not present M1 = 0 in
  1D as evidence beyond that. This remark is tier C until another reader checks the lemma.
- **N7 (2D scope).** As PREREG §5 says, 2D "Euler type" means the finite criterion (ii) up to M = max(400, 20N(μ)),
  and L5 is unproved. M1 = 0 in 2D supports "Π2 ⇔ criterion (ii)", not "Π2 ⇔ Euler type". RESULT's table header is
  correct; keep that wording wherever the result is quoted.
- **N8.** Running my scripts left an ignored `verify/__pycache__/` (matched by `.gitignore`). I could not delete it
  (no `rm` in this session); it will not be committed.

## 6. Commands (verifier)

All under `flock /mnt/data/xdev-cache/leech-olean/lean.lock taskset -c 2,3 nice -n 19`, one job at a time, between
11:22 and 11:40 CET on 2026-12-18. Total compute ≈ 4 min.

```
python3 -I verify/v1d.py /mnt/data/xdev-cache/f18/e1_results.json                       # 21.5 s
python3 -I verify/v2d.py /mnt/data/xdev-cache/f18/e3_results.json                       # 26.9 s
/mnt/data/xdev-cache/venv-arb/bin/python3 -I verify/v4.py                               # 21.7 s
/mnt/data/xdev-cache/venv-arb/bin/python3 -I verify/mutants.py /mnt/data/xdev-cache/f18/e1_results.json /mnt/data/xdev-cache/f18/e3_results.json   # 1.5 s
/mnt/data/xdev-cache/venv-arb/bin/python3 -I E4/e4_q5_zero.py $S/out/e4_reduced.json 260 120   # (fresh clone) 19.8 s
```

SHA-256 (verify/): v1d.py `d2c9b061…`, v2d.py `3ef4bb57…`, v4.py `19c163ea…`, mutants.py `dbffbda2…`.
Re-run stdout hashes (scratch): e1 `0ec41445…`, e2 `29099528…`, e3 `68b704e7…`. These differ from the producer's
only in the timing fields.

Tier: nothing promoted. Reachable after Xav's decision: B for the E1–E3 outputs (exact). E4 is a negative search
with no certificate, so no tier applies to the absence statement. The zero-free bound in §3.3 is C (verifier's own,
unchecked).

# F16 / D verification (independent adversarial check)

Verifier report, 2026-12-16. I did not edit the producer's files. Prereg: ../PREREG.md section D.
I read RESULT.md and LOG.md, re-ran the decisive scripts, wrote my own independent code (different
box/bound logic, a fourth search method, a different Gram-inverse check), and tried to break the central
exact claim (Lemma E) and the kill re-check. Compute used throughout: `taskset -c 2,3 nice -n 10`,
`ulimit -v 4000000`, `/mnt/data/xdev-cache/venv-jax-uv/bin/python -I`.

## Overall verdict: ACCEPT, with one tier-labeling correction

The headline is correct: U5 stays at sqrt2, the gap [7/5, sqrt2] is still open, kill is not triggered.
The central new fact (Lemma E) is correct and reproduced exactly by independent code. The refutation of
the "universal per-cone cap" idea is correct and reproduced exactly, and survives a fourth independent
search method I ran (simulated annealing, my own code, fresh RNG seed). One thing in the *handed-up summary*
(not in RESULT.md itself) mislabels a float result as "[B exact]"; see Finding 1. Nothing else I tried moved
any number or changed any conclusion.

## What I re-ran and what I found

**Lemma E, exact arithmetic (it04).** I ran `it04_exact_face_lambda5.py` verbatim: it printed
N(P)=2/5, det(P)=32/16807=(2/7)^5, N(Q)=49/10, all exact Fractions, byte-identical to RESULT.md's claims.
I then wrote my own independent script (not reusing the producer's `qf`/box-search code) that:
- builds P from the same exact lam and the same 15 A5^3 minimal vectors from `common.py`,
- derives a *rigorous* per-coordinate enumeration bound from the Cauchy-Schwarz/ellipsoid inequality
  |z_i| <= sqrt(r2 * (P^-1)_{ii}) for a search radius r2 well above the claimed minimum, instead of trusting
  the producer's unexplained choice of box=3,
- found the bound only requires box <= 2 for P (radius 0.9) and box <= 3 for Q (radius 5.9), so the
  producer's box=3 search was provably complete, not just "stable" as LOG.md's it03 row hedges,
- re-derived the exact minimum independently: N(P)=2/5 at z=(0,0,1,-1,1), N(Q)=49/10 at z=(1,-1,-2,-2,-1).
Also checked P*Q = I exactly over Fractions (independent Gaussian elimination), confirming Q really is P^-1.
Result: Lemma E's numbers are correct and now have a certified-complete search behind them, not just an
unjustified box size. This is a minor rigor gap in the producer's script (box=3 was right but undocumented
as provably sufficient), not an error in the result.

**det-normalisation identity.** I checked by hand that normalised_N(L*) = N(P)/det(P)^(1/5) and
normalised_N(L) = N(Q)*det(P)^(1/5) are the correct covolume-1 rescalings of P and Q=P^-1 (since
det(Q)=1/det(P), scaling Q's Gram by det(P)^(1/5) exactly fixes its determinant to 1). The det(P)^(1/5)
factors cancel in the product, so raw N(P)*N(Q) = normalised product always, for any lattice, not just at
Lambda_5. This is a correct general identity, not a typo or sign error, and it's the right justification for
reporting "raw product" as the all-purpose quantity in it08/it09.

**The refuted universal cap, D5 counterexample (it08).** I ran `it08_d5_NQ_ascent.py` verbatim: got
N(P)=0.393189, N(Q)=4.920333, product=1.934621, matching RESULT.md exactly. I then wrote a fully independent
script using plain brute-force box search (not the producer's `fincke_pohst` routine) with its own rigorous
ellipsoid bound, loading the same saved float lambda from F15's scratch directory, and got the identical
numbers to 6+ decimals (N(P)=0.3931890865.., N(Q)=4.920332643.., at integer vectors (0,0,1,-1,-1) and
(1,1,2,1,1) respectively). The counterexample to "N(Q(lam)) <= 49/10 universally" is real and reproducible by
a second, independently-written method.

**Kill re-check (it09) plus a fourth search method.** I ran `it09_product_ascent_both_cones.py` verbatim:
A5^3 best = 1.960000000, D5 best = 1.934621097, matching RESULT.md exactly. I then wrote my own simulated-
annealing ascent (different algorithm, different RNG seed 777, different step/temperature schedule) over
both cones' simplices, 100 restarts each, mixing random starts and small perturbations of the known optima.
Result: A5^3 best = 1.9599999999999973 (= 49/25 to float precision), D5 best = 1.9346210974625357 (same point
as before). Nothing above 49/25 found by this fourth method either. I also ran 200 *purely random* restarts
(no seeding at known optima, different algorithm, lower budget) as a planted-fault-style stress test: this
weaker search only reached 1.68-1.76, well under 49/25 - it did NOT find a violation, but it also badly
under-shoots the true optimum, which is exactly the failure mode the producer already disclosed for weak
search methods (it01, it05-it07 in LOG.md). This is a useful sanity check, not a contradiction: it shows the
producer's own caveat ("absence of a counterexample from a weak method is weak evidence") is accurate and
not overstated in the other direction either (a weak method here still didn't manufacture a false positive).

**Cone/vector-count sanity check.** I independently loaded `common.py`'s `perfect_forms(5)` and counted
minimal vectors: D5 has 20 (matches Reduction R's "9 thin directions" context and Lemma L's "10+10 pairs"
language), A5^3 and A5 have 15. These match the numbers implicitly assumed throughout LOG.md/RESULT.md
(`assert len(Svecs) == 15` in it04, etc.). No mismatch found.

**A5-cone exclusion arithmetic.** RESULT.md's aside "5c(A5) = 5/3 < 49/25... 5/3 = 1.667 < 1.96" is correct
arithmetic (5/3 = 1.6667, 49/25 = 1.96), and it correctly follows from Theorem 1's own established cone cap
c(A5) = 1/3 (reused from F15, already independently verified in F15_night/D/VERIFY.md at [B exact]). I did not
need to re-derive Theorem 1 itself: it was already checked by a separate verifier that night and is reused
unmodified here.

## Findings

**Finding 1 (tier-labeling slip, in the handed-up summary only, not in RESULT.md) [important, process].**
The producer's final report to the orchestrator (the "proved" field I was given to review) contains the
line: `Also [B exact, negative]: the candidate universal bound N(Q(lam))<=49/10 ... is refuted by an
exact-enough float counterexample in the D5 cone (N(Q)=4.920333, reproducible)`. Tagging a float-search
counterexample as "[B exact]" contradicts the prereg's tier discipline (floating-point search results are
[X], not [B exact]) and contradicts the producer's OWN written RESULT.md, which correctly tags this same
fact "Attempted strengthening, refuted (it05-it08) **[X]**." I grepped both RESULT.md and LOG.md for the
phrases "B exact, negative" and "exact-enough": neither appears anywhere in either file. So the actual
written deliverable (RESULT.md) is tiered correctly; only the prose summary relayed to me overclaims the
tier for this one item. This should be corrected wherever that summary is read on its own (it would mislead
a reader who only sees the chat-level report and not RESULT.md). I recommend the producer re-state that line
as "[X]" to match RESULT.md, or drop the tier tag from that clause entirely.

**Finding 2 (minor, nit).** `it04_exact_face_lambda5.py` uses box=3 for both the N(P) and N(Q) exact minimum
searches without any in-script justification that box=3 is large enough to be a *complete* enumeration (LOG
row it03 says only "min found stable at box 2 and 3", which is evidence of stability, not completeness). I
confirmed independently (see above) that box=3 is in fact more than sufficient for both searches (true
bound: box<=2 for P, box<=3 for Q), so the result is correct, but the producer's own exact-tier script does
not itself carry a certificate of completeness. This is a documentation gap in an otherwise correct result,
not a correctness error.

**Finding 3 (minor, nit, phrasing).** RESULT.md's line "any proof of U5 = 7/5 must bound the raw BILINEAR
product N(P(lam))*N(Q(lam)) directly and jointly over lam - it cannot be split into two separate,
lam-independent caps on N(P) and N(Q)" is slightly broader than what was shown. What was actually shown is
that one specific decoupling scheme (a flat universal cap N(Q(lam))<=49/10 combined with the existing
N(P(lam))<=2/5) is refuted. That is correctly disclosed elsewhere in the same document ("this specific
strengthening" / "not proved here"), so I read the "must" sentence as a summary of this specific finding
intended in context, but taken in isolation it overstates what was actually ruled out (it does not rule out
every conceivable decoupled or partially-decoupled certificate, only the simplest flat-cap one tested).

No other discrepancies found between the claims in RESULT.md/LOG.md and what I could independently
reproduce. No planted fault I introduced (independent box/bound logic, independent matrix inverse, a fourth
optimisation algorithm, a weak-search stress test) turned up a number that disagreed with the producer's, and
none found a lattice above 7/5 + 1e-9.

## Headline I can endorse

Track D (dimension-5 gap) did not lower the certified bound: U5 stays at sqrt2 and the gap [7/5, sqrt2] is
still open. The new exact fact (Lemma E, verified independently with a rigorous completeness bound) shows
Bavard's Lambda_5 saturates Theorem 1's A5^3 cone cap exactly (N(P)=2/5, N(Q)=49/10, raw product=49/25
exactly), correcting an F15 [X]-tier diagnostic that had missed this point. A natural universal per-cone
strengthening (N(Q(lam))<=49/10 for all lam) is refuted by a reproducible D5-cone counterexample (verified
independently with different code: N(Q)=4.920333, joint product 1.934621 still under target). Kill is not
triggered: four independent search methods now agree (the producer's three, plus my own simulated-annealing
run) that the maximum of the raw product found anywhere in the D5/A5^3 cones is 49/25, at Lambda_5, with
nothing above it - still non-exhaustive [X] search, not a certified exclusion. One line in the producer's
handed-up summary mislabeled a float result as "[B exact]"; the underlying document (RESULT.md) is tiered
correctly as [X], and I recommend fixing that one line in future summaries.

## Reproduction (verifier's own checks; run from this directory)
```
# reproduce producer's exact Lemma E
/mnt/data/xdev-cache/venv-jax-uv/bin/python -I it04_exact_face_lambda5.py
# reproduce producer's D5 counterexample and kill re-check
/mnt/data/xdev-cache/venv-jax-uv/bin/python -I it08_d5_NQ_ascent.py
/mnt/data/xdev-cache/venv-jax-uv/bin/python -I it09_product_ascent_both_cones.py
```
My own independent scripts (rigorous-bound box check for Lemma E, brute-force cross-check of the D5
counterexample, simulated-annealing fourth search method, weak-search stress test) were written ad hoc in
/tmp for this review and are not saved in this directory (nothing was added here beyond this file).

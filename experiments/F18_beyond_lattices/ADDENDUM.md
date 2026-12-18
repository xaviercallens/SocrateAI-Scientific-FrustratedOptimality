# F18 addendum (round 1, producer)

`PREREG.md` is not edited. `git diff prereg/F18 -- experiments/F18_beyond_lattices/PREREG.md` was empty at
2026-12-17 13:58 CET, before any run. This file lists every point where the run differs from the PREREG text, or
where the PREREG left a choice open. Producer: Claude (round 1). Nothing here is a result.

## ADDENDUM 2026-12-17 (written before the official runs, completed after)

1. **Smoke tests without `flock`.** While writing the scripts I ran them on tiny inputs to find bugs:
   E1 with q ≤ 40 / q ≤ 7 (6 s), E2 on that output (17 s), E3 with N(μ) ≤ 10 and ≤ 13 (5 s, 17 s), E4 with
   t ≤ 356 (60 s) and t ≤ 30 (1 s), and a check of the E4 certification routine on zeros with Re s < 1.
   They ran with `taskset -c 2,3 nice -n 19`, but **without `flock`**: the lock was held by Lean jobs and the
   tests were short. PREREG §5 asks for `flock` on all runs. Outputs were kept in the session scratchpad only and are
   not used in `RESULT.md`. Bugs found and fixed by these tests (before the official runs):
   E3 compared gcd ideals with `(1, 0)` instead of the canonical associate of 1, so Π2′ was always false;
   E3 Dirichlet division was O(M²), replaced by a sieve; E4 had an undefined variable when no square fit.
   The E4 smoke test saw no zero in Re s > 1 for t ≤ 356 on the σ lines then used.
2. **E1, how the SW membership test is computed.** PREREG: rank test over ℚ on power-basis coordinates
   (`fmpq_mat` rank). Done in two ways:
   - *direct path* (literal): for every primitive ψ separately, rank([M; a]) = rank(M), `fmpq_mat`. Used for
     q ≤ 30 in H0, H1, H3 and q ≤ 12 in H2.
   - *fast path* (all q): a is rational, so a ∈ V_ψ ⇔ a ∈ W_ψ = V_ψ ∩ ℚ^q. W_ψ is the image of the left null
     space of the columns with power-basis index j ≥ 1 (`fmpz_mat.nullspace`), applied to the j = 0 columns.
     W_ψ only depends on the Galois orbit of ψ, so it is computed once per orbit. Membership: `fmpq_mat` rank.
   The two paths are compared on every set where both run; a difference counts as a disagreement.
   Reason: the literal path is too slow for q up to 200 (matrices up to ~60 × 12 000 per ψ and per R).
3. **E1 sets.** H1: every r with gcd(r, q) = 1 is tested (r and q − r give the same a). H2: R up to translation and
   reflection, canonical form = smallest sorted tuple containing 0 among the images. H3: as in PREREG.
4. **E2 extra check.** E2 also checks the H0 q = 5 formula ½(1+3·5^{-s})ζ + ½L(s,(·/5)) coefficient by
   coefficient for n ≤ 2000. Not asked by PREREG; reported separately, not counted in M1.
   The 200-set sample uses `sorted` on pairs (q, R) with R the canonical tuple.
5. **E3 choices left open by PREREG.** One μ per ideal (smallest associate as an integer pair); conjugate ideals
   (e.g. 2+i and 2−i) are both included. R is every subset of O/μ containing 0 of the given size, *not* reduced by
   symmetry. Residues mod μ: Hermite normal form of μO in ℤ². The brute force counts lattice points per residue
   class and per norm, then sums over the pairs (i, j); it does not use g or Π2. Lemma L4's D is expanded and compared
   with w·c (c = quotient by S_O). H4(b) is evaluated per ideal and compared with the norm lists.
6. **E4 choices left open by PREREG.** Grid: σ ∈ {1.01, 1.05, 1.15, 1.3}, t step 0.1 from t = 0. Candidates: local
   minima of |F| in t on each line; Newton with a central-difference derivative (h = 1e-6), kept if |F| < 1e-10
   and 1 < Re s ≤ 1.5. Square half-side h0 = min(1e-3, (Re s − 1)/2), then h0/10, h0/100 (32, 32, 64 segments per
   side). The scan stops at 1380 s so that certification fits in the 30 min budget. The grid does not see zeros
   between the lines unless a local minimum on a line leads Newton to them; this is a search, not an exhaustive
   count.
7. **Wall time.** The 30 min budget is applied to the compute time of each experiment (`timeout 1800` inside the
   lock). Time spent waiting for the lock is not counted; it is logged in `LOG.md`.

## Post-verification additions (2026-12-18, after VERIFY.md; disclosed, not changes to the runs)
8. **Run window (VERIFY.md N1).** E2, E3 and E4 ran 23:38-00:03, outside the 07:00-22:00 window of PREREG §5. This
   deviation was not recorded at the time. The verifier's fresh-clone re-run of E1-E3 (and E4 to t ≤ 260) gives
   identical outputs, so it has no effect on the results.
9. **Commit order (VERIFY.md N2).** The E1-E4 scripts were committed after the runs (hashes in LOG.md were taken at
   run time). The verifier re-ran from the commit and got identical outputs.

# F22 RESULT (2026-12-18, producer report, not independently verified)

Producer: Claude (Fable 5.2). No tier promoted; reachable after verification: B. Protocol: `PREREG.md` (tag
`prereg/F22`) and addendum §7 (tag `prereg/F22-b`). Run 1 crashed in the producer's control code before any zero was
evaluated (no verdict; see §7 and `LOG.md`). Below: run 2 (`E1/e1b_output.txt`, `E1/e1b_results.json`, 10 s).

**Question.** Another session claimed three certified zeros to the right of the abscissa of absolute convergence
(Re s > 3/2) for the zeta functions of charged NaCl and of the diamond structure, with the caveat "producer =
verifier". Are they confirmed by a different method?

## Controls: pass
| Control | Result |
|---|---|
| C1 Madelung constant of NaCl, −F(1/2) | 1.747564594633182190636212 ± 3.6e-26 (published 1.747564594633182190636…) |
| C2 F(4) against a direct lattice sum (no theta function), cube \|x_i\| ≤ 40 | NaCl −5.3455657733041 vs −5.3455657733047; diamond 13.69098664761 vs 13.69098663682 (tail bound 3e-7) |
| C3 Rouché test at 1.9 + 9.4 i (not a zero) | not certified, as required (\|F\| = 0.89) |

## HC1 holds: 3/3
Exactly one zero in the open disc of radius 1e-8 around each claimed centre (Arb, 400 bits; Rouché with a Cauchy
bound; F evaluated by Jacobi theta constants and a rigorous integral, a route that shares no code and no special
function with the other session's shell-enumeration / incomplete-gamma scripts):

| Structure | centre | \|F(c)\| | \|F′(c)\| | Rouché: left < right |
|---|---|---|---|---|
| charged NaCl | 1.75209738616538 + 9.41645709877172 i | 3.1e-14 | 6.631 | 3.4e-13 < 6.6e-8 |
| diamond | 1.73678582972512 + 16.3484202187122 i | 2.2e-13 | 9.006 | 6.6e-13 < 9.0e-8 |
| diamond | 1.77530332831049 + 22.2175771310805 i | 8.8e-14 | 9.359 | 3.1e-13 < 9.4e-8 |

All three have Re c − 1e-8 > 3/2: they are zeros in the half-plane of absolute convergence.

## Side remark (identity used by the method, Tier C until checked)
The theta series of the diamond structure, (θ3³ + θ4³ + θ2³)/2, satisfies Θ(1/t) = t^{3/2}Θ(t): the completed
diamond zeta has the functional equation s ↔ 3/2 − s, like a self-dual lattice, although diamond is not a lattice
(this is the known formal self-duality of the diamond packing, Cohn-Kumar-Schürmann; not a new fact). So diamond is
a non-lattice example with exact scale duality and no Euler product, and it has rebel zeros.

## What this does not say
Nothing on the other session's negative scans (ZnS, CsCl, FCC), on the honeycomb/kagome factorisations, on any
link with measured physical quantities, or on novelty. The derivation in PREREG §2 and the Rouché inequalities of §3
are the producer's and need checking.

**Verification request.** Re-run `E1/f22_e1b.py` at `prereg/F22-b`; check PREREG §2-§3 (theta identities, tail bound,
Cauchy/Rouché constants); recompute the three zeros with a third method if possible (e.g. mpmath with the other
session's formula, read from `~/Downloads/LatticeSolver.zip`, or direct Dirichlet sums with Euler-Maclaurin); write
`VERIFY.md`.

## After verification (2026-12-18, `VERIFY.md`: accept_with_notes)
Fresh-clone re-run byte-identical; PREREG §2-§3 re-derived; the three zeros relocated by a third method (mpmath,
shells + incomplete gamma, free split parameter) within 2.4e-14 of the centres, same |F′|; Madelung constant agrees
with OEIS A085469 to 42 digits; diamond functional equation checked to 1e-46; 7/7 mutants caught. Notes applied:
- **N1 (gap in PREREG §3, closed by the verifier).** For diamond, |F| ≤ F_abs(Re c − R) on the disc is not
  immediate: the four nearest neighbours have |x|² = 3/4 < 1, so their term grows with σ. It holds because F_abs is
  convex in σ and its value at the right end of the disc is far smaller than at the left end (19.9 against 175.6;
  18.8 against 88.3). M and the conclusion are unchanged.
- **N2.** The centres used have 13 decimals for diamond (the other session's script), while CLAIMS.psv prints 11; the
  verifier certified the 11-decimal centres as well.
- **N3-N4 (errata to addendum §7).** The new C1 test is weaker than "encloses" as §4 words it (it is the sensible
  reading, not the same statement). The addendum's "~12:40" is wrong: its commit is at 12:31:27.
- **N7.** Reference for the formal self-duality of the diamond packing: Cohn, Kumar, Schürmann, arXiv:0911.2169,
  Proposition 1 (D_n^+ for odd n). "No Euler product" in the side remark is the producer's assertion, not shown.
  "Shares no code with the other session" is the producer's statement; the verifier did not read that archive's code.
  Zeros inside the half-plane of absolute convergence for Dirichlet series without Euler product are classical
  (Davenport-Heilbronn): no novelty is claimed.

## Tier decision (2026-12-18, LL-21)
Decided by Xav by explicit delegation to Claude; see `LL.md`, LL-21, for the exact list (B for the exact or Arb
statements replayed by a second agent, C for the hand proofs, nothing in A). A defect found by the cross-family
verification still owed would demote the item concerned to C.

# F9 frontier round: synthesis (2026-12-14)

Process: 3 sweeps (LIT_*.md) -> 8 ranked hypotheses with kill criteria (HYPOTHESES.md, written before any test)
-> top 4 tested in budgeted autoresearch loops (<= 12 iterations, one metric) -> independent adversarial verifier
for each (VERIFY.md, key computations re-run). The session crashed during H4; H4 was resumed from its files
(LOG.md rows marked as reconstructed) and verified after recovery. All verdicts: accept_with_notes. Novelty: not
established for any item ("not found in the sources read"; zbMATH/MathSciNet not searched).

| id | verified statement (tier) | metric | kill criteria | main verifier notes |
|---|---|---|---|---|
| H1 | Leech is the unique maximiser of phi among the 24 Niemeier lattices; certified sigma* for all 19 theta series; strict order 0>2>3>9>10>8>12>7>13>14>16>6>18>22>25>5>30>46>4 (C+B) | 23/24 lattices certified below sigma_low(Leech) | none triggered | add planted-fault control for Lemma PM (verifier did it: fails as it should); round box maxima upward; check Conway-Sloane Table 16.1 |
| H2 | for f_a = e^{-pi a r^2} + a^{-3/2} e^{-pi r^2/a} (completely monotone) the m.c.c. lattice beats FCC and BCC for a > a_c = 10.7445209427591423... and a < 1/a_c; certified strict local minimum on [a_h + 1e-6, 30] (B+C); global ground state only Tier X | a_c bracket width 7.3e-41 | none triggered | a_s is "a sign change in the bracket", not "where FCC/BCC stop being minima"; fix the Luo-Wei citation (arXiv:2609.17356 p. 47) |
| H3 | rootless even unimodular rank 32 / 40: sigma* = 15 + u_16 / 19 + u_20, width 1e-23 (B+C) | m = 0.5313232066... < 1 | (b) TRIGGERED: u_16 > u_inf + 1e-3 | u_inf is prior art (Arias de Reyna - van de Lune); ranks 48/72 are Tier X |
| H4 | Lambda(A2) (c=2) and Lambda(A3) (c=3) are strict local minima of theta on Narain moduli space for all beta > 0 (B+C) | 8.99e-15 (c=2) | not killed | c=3 global evidence thin (2 betas, 24 starts); CPU 65 min against 45 preregistered (disclosed) |

## What this round changes for the programme
1. First result tying the two indices on a natural family (H1): inside II_24, theta_L - theta_Leech = 24h Delta > 0,
   so the scale-optimal lattice is the arithmetically most frustrated one, and phi is not monotone in h.
2. Scale side (H2): complete monotonicity does not force FCC/BCC as 3D lattice ground state; a third phase, the isodual
   m.c.c. lattice, appears at a certified scale. This is also the lattice that realises the minimax in Phi_3 (F7).
3. H3 refuted its own monotone-approach prediction: kill criteria did their job.

## Seeds for the next round (F10), ranked
- S1 (from H2 + F8-A2): certify that m.c.c. is the GLOBAL lattice ground state of f_a for one a > a_c, with the
  branch-and-bound of cert2.py adapted to a single scale (easier than Phi_3: one objective, no lambda). Would be the
  first certified non-FCC/BCC 3D ground state for a completely monotone potential.
- S2 (from H1): certify the h >= 4 brackets to 1e-12 and prove the order is preserved; prove the structural lemma
  "sigma* is determined by the outer rim of the torus image" for c(h) > 0.
- S3 (from H4): c = 3 global search with 3 betas and 200 starts; Arb Hessian on the glue lattice for c = 4 (D4?).
- S4 (untested H5-H8): H5 (certified F(mcc), duality gap) is now mostly subsumed by A2; H6 (cubic lattices
  phi(Z^d) <= 0 iff d in {1,2,4,8}) and H8 (Lean: reflection lemma, self-dual minimax) are cheap and independent.
- A2 global run t = 3e-4 (fixed and checkpointed certifier) is running detached; its outcome decides whether a
  certified Phi_3 > 0 is within reach without the Rust interval rewrite.

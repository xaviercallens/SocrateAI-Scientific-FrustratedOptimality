# F8 decisive axes: results and verification status (2026-12-14)

Producers and adversarial verifiers ran as workflow wf_50fba6b8-e77 (resumed after a session crash; partial files were re-checked, not trusted).

| Axis | Result | Tier | Verifier |
|---|---|---|---|
| A1 Hecke, even unimodular | T1 proved for all ranks 2k = 0 mod 8: phi <= 0 iff theta_L eigenform iff 2k in {8,16}; for 2k >= 24 infinitely many zeros with Re s > k (Davenport-Heilbronn / Booker-Thorne style, Eisenstein + cusp case) | C (with cited classical tools), B for controls | accept with notes |
| A2 certified Phi_3 | NOT reached. No global bound (only Phi_3 >= 0). Local only: F_S >= 6.0e-4 on the box mcc +/- 0.0234 (not a Phi_3 bound). Global cover left 72-84% open at t = 3e-4 | B (local) | accept with notes (partial) |
| A3 Leech sup Re rho | sigma* in [12.926341700473371443327716103128143, 12.926341700473371443327716103128569], width 4.26e-31 (start 0.7256); second run (radius list fixed) NOT yet independently verified; first run verified at width 1.0e-27 | B/C | accept with notes |
| A4 Lean rank-2 Poisson | R1, R2 reached (sorry-free, standard axioms only). R3, R4 NOT reached; R2 is Gaussian only and adds no constraint on DeficitIdentity | Lean | accept with notes |

Open items from verifiers: theorem numbers of several cited results unchecked (A1); novelty relative to Epstein-zeta literature not established (A1, A3); negative controls weak (A2, A3); Mathlib names in A4_MATHLIB_NOTES.md not fully re-checked.

## Round 2 (2026-12-14 evening)
- A1: literature check (read-only) found no statement of T1; several sources unread (Cassels, Bombieri-Mueller, Righetti, Fujii). Wording in the papers is now 'application of known methods, no priority claimed'.
- A3: radius list fixed; bracket [...103128143, ...103128569], width 4.26e-31; real negative controls added; NOT independently re-verified.
- A4: Poisson2Mix.lean (R3m, Gaussian-mixture Poisson on rank-2 lattice cosets), re-compiled by me: 0 sorry, standard axioms only. R4 still open (see A4_lean/A4_LOG.md round 2 for gaps).
- A2: not retried.

## Update 2026-12-15: A2 REACHED
Phi_3 > 3e-4, computer-assisted global certificate (Arb branch and bound, cert2.py sha256 df5d4de4..., complete cover of the
Minkowski-reduced domain, exact threshold 3/10^4), checked by two independent verifiers (VERIFY_global_math.md,
VERIFY_global_code.md) whose notes were fixed before the final run. Domain lemmas cited (Tier L). Details:
A2_phi3/CERTIFICATE.md, section GLOBAL CERTIFICATE. F10 S1 (m.c.c. as global ground state of f_16): not proved, see experiments/F10_S1.

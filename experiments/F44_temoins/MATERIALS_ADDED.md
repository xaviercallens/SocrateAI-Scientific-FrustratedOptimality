# cert_check_g: seven materials added by the producer (22 Dec 2026)

agy's `cert_check_g` covered nacl, cscl, zns, cb2d, cb2dshift, e8. To certify F46 and F47 the producer (Claude) added
**cs, fcc, bcc, cuprite, perovA, perovB, perovO**, and merged every `torus_g` material into one file.
**These additions are producer code and are NOT verified: V2 by agy is owed** (see `CONSIGNE_AGY_relance.md`).

All seven are subsets of Z³ in the stated coordinates, so they reuse agy's Z³ enumeration, Z³ tail and C2 machinery,
scaled by q_max = max|q(x)| (1 for cs, fcc, bcc; 2 for cuprite; 4 for the perovskites). q_max multiplies **both**
`tail_upper` and the C2 lower bound, so the C2 control keeps its strength.

Charges: cs q = 1; fcc q = 1 on x₁+x₂+x₃ even; bcc q = 1 when the three coordinates have equal parity;
cuprite (coordinates ×4, O origin) +2 on (0,0,0) and (2,2,2) mod 4, −1 on (1,1,1), (3,3,1), (3,1,3), (1,3,3) mod 4;
perovskite (coordinates ×2) by parity sum of x + offset: 0 → +2, 3 → +4, 2 → −2, 1 → 0, with offsets (0,0,0), (1,1,1), (1,1,0).

New unit test `coefficients_first_terms_f46_f47_materials` checks the first coefficients of all seven against the values
the Python enumerations produced, and that the uncharged ones never change sign while the charged ones do. 10/10 tests pass.

**Wurtzite is deliberately NOT added**: its tail needs a covering-radius argument for a 4-point hexagonal basis, which
is not written. `torus_g` has it (tier X search only); the checker must not pretend to certify it.

## First certified strip beyond the three crystals of the article
```
torus_g cs 13 20000 2.24 2.24 0.1 20000000 0.02 <dir> smooth o2      -> CERT_NO_ZERO(f64), 4779 nodes
cert_check_g cs cert_cs_2.2400.json 2.2395 2.2405
  -> cs strip [2.2395,2.2405] terms=852 slack=[0.5661846] leaves=2390 first_order=2306 second_order=84
     certified=True worst_lower_bound=[8.7576542e-4]
```
Note for whoever re-runs F46/F47: the certificates already in `X/certs/` were produced with **pad 0**, which leaves no
room for the strip term E that the checker adds; they are rejected. The searches must be re-run with a pad
(0.02 works for cs at a strip width of 0.001).

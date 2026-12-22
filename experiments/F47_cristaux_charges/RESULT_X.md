# F47 — RESULT, stage X (22 Dec 2026)

PREREG `PREREG.md`, tag `prereg/F47`, unchanged. **Tier proposed: X (f64 search).** No tier set by the producer.
Output: `X/search.txt`. Certificates are kept out of git (`X/certs_sha256.txt`).

## Prediction confirmed: every target is reached

| case | dominance | target σ_T | target reached | lowest σ with CERT_NO_ZERO | nodes there | first UNDECIDED |
|---|---|---|---|---|---|---|
| cuprite Cu₂O | 2.1536 | 2.10 | yes | 2.10 | 3 038 995 | 2.05 |
| perovskite, origin A | 2.5009 | 2.45 | yes | 2.25 | 1 394 799 | 2.20 |
| perovskite, origin B | 2.0208 | 1.97 | yes | 1.97 | 84 039 | 1.92 |
| perovskite, origin O | 2.0638 | 2.01 | yes | 1.96 | 694 659 | 1.91 |

The PREREG predicted that each target would be reached, as for NaCl, CsCl, ZnS, cs, bcc and fcc. It is.
The rungs below each target are exploration, not prediction.

## Status and limits
- f64 searches at single σ values with pad 0: **not** certified strips. The interval checker rejects pad-0 certificates
  because it adds a strip term; `experiments/F46_F47_certify/` re-runs the searches with pads and then checks them.
- Earlier, verified parts of F47: the theta forms (`theta_check.py`, agreement 10⁻³¹), the dominance thresholds
  (`dominance.py`), and the Madelung constants against Glasser 2012 through RS26 (`madelung_check.py`, two independent
  routes agreeing to 10⁻¹⁵, plus a sign typo found in RS26 eq. 159).
- Fluorite CaF₂ is not searched: its sum is 4 × the zinc-blende sum (F38 addendum 4), so it has the same zeros.

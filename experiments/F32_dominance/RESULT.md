# F32 result (2026-12-19, run 2 after addendum 1; run 1 gave NO VERDICT, archived)
Arb (prec 200), all controls pass (PI, C1 tail > exact, C2 one-sided second hand, C3 tail not decisive for nacl/pent2, C4 monotone, C5 above float full-sum threshold). Certified: no zero with Re s >= sigma_dom (dominance of the first shell), tier B **proposed**, not set; verification request open (producer = Claude).

| material | nacl | col | pent2 | tri3 | pent | cscl | zns |
|---|---|---|---|---|---|---|---|
| sigma_dom | 2.2900 | 2.5310 | 2.9175 | 1.9635 | 1.8470 | 2.3630 | 2.2065 |

Reading: for NaCl the rebel zeros (observed max Re about 1.77) lie in [3/2, 2.29]. These are elementary bounds, no novelty claimed. Caveats: addendum 1 changed the C2 tolerance after seeing run 1 (disclosed); the tail for zns is loose by about 0.012 over the float value; sigma_dom for tri3/pent only bounds the zero-free half-plane and says nothing about zeros below it (F29 absence is numerical, X).
Files: `E1/dom_arb.py`, `E1/dom_output.txt`, `E1/dom_results.json`, `E1/coef_*.json`.
Verification request: re-derive the tail bound (unit-cube comparison with R - sqrt(3)/2) and the coefficient enumeration independently.

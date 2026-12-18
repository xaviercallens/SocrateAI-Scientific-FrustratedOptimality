# F24 ADDENDUM (2026-12-18): missing factor `1/2` in control `C0c` (`Z_diamond`)

- **Run 1 (`prereg/F24`, commit `0238fc2`):** Aborted with `AssertionError: C0c fail at n=3` after `3.453 s`.
  All 2D crystals (`C0a`, `H1`, `H2`), all 12 3D geometric assertions (`C0b`, including `Laves_K4`, `hyperhoneycomb`,
  `hyperkagome`, `trillium`, and `trillium ⊔ hyperkagome == pyrochlore`), and `C0d` (`r_3(1..7)`) passed.
- **Root cause:** In `PREREG.md` §2 `C0c`, I wrote `Z_diamond = 4^{-s} Z_FCC + Z_BCC − 4^{-s} Z_SC`, omitting the factor
  `1/2` on `Z_BCC − 4^{-s} Z_SC`. In `(4ℤ)³` (`k = 8`), each odd octant `(±1, ±1, ±1)` has multiplicity `δ_R = 4`, so
  `δ_R / k = 4/8 = 1/2` (giving `a_diamond(3) = 8/2 = 4`, matching diamond's coordination number `z = 4`, not `8`).
- **Correction (committed under tag `prereg/F24-r1b` before re-run):** Change `C0c` assertion to
  `Z_diamond = 4^{-s} Z_FCC + (1/2) (Z_BCC − 4^{-s} Z_SC)` (`a_map["diamond"][n] == fcc_s4[n] + Fraction(1, 2) * (a_bcc[n] - sc_s4[n])`).
  No hypotheses (`H1`–`H4`), crystals, parameters, or thresholds were modified. `PREREG.md` remains untouched.

# F26 ADDENDUM (2026-12-18): `SP(h)` golden-section lower bracket clipped `h < 0.15`

- **Run 1 (`prereg/F26`, commit `ff3319d`):** Aborted with `C0b failed: s5_star=15.656451456028083` after `0.009 s`
  (`C0a-ico` Thomson `E_0(12) = 49.165253057629`, diff `3.55e-14`, passed). Archived at `E1/f26_run1_failed.txt`.
- **Root cause:** In `E1/f26_sphere.rs`, `golden_min` for the square pyramid `SP(h)` searched `h ∈ [0.15, 0.75]`.
  For `N = 5` on `S²`, the square-pyramid Tammes limit (`s → ∞`) has its base on the equator `h = 0` (all 8 edges have
  length `√2`), so at `s ≈ 15.048` the true optimal height satisfies `0 < h* < 0.15` and was clipped at `0.15`.
- **Correction (committed under tag `prereg/F26-r1b` before re-run):** Widen the 1D `SP(h)` golden-section search
  interval from `[0.15, 0.75]` to `[0.0, 0.75]` (and add `sp_5(0.08)` to `symmetry_seeds(5)` for high-`α` Gaussians).
  No hypotheses, target tolerances, or other parameters are changed. `PREREG.md` remains untouched.

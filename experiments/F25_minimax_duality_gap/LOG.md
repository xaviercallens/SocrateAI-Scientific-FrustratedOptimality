# F25 LOG (`FD-O2`: 3D minimax duality gap & geodesic convexity)

- **Producer:** Google Antigravity (Gemini)
- **Frozen preregistration commit / tag:** `889c0b2` / `prereg/F25` (2026-12-18)
- **Source:** `experiments/F25_minimax_duality_gap/E1/f25_duality.rs` (unmodified after tag `prereg/F25`), linked against `rust/frustopt/src/lib.rs` (unchanged).
- **Build command:**
  ```bash
  rustc --crate-type lib --edition 2021 -O rust/frustopt/src/lib.rs -o /home/antigravity/red_team_work/f25_build/libfrustopt.rlib
  rustc --edition 2021 -O --extern frustopt=/home/antigravity/red_team_work/f25_build/libfrustopt.rlib experiments/F25_minimax_duality_gap/E1/f25_duality.rs -o /home/antigravity/red_team_work/f25_build/f25_duality
  ```
- **Run command:** `/home/antigravity/red_team_work/f25_build/f25_duality > experiments/F25_minimax_duality_gap/E1/f25_output.txt 2>&1`
- **Completed run:** `rc = 0`, wall time `39.846 s` (internal timer `39.84 s`).
- **Artifacts:** `E1/CMD.txt`, `E1/f25_time.txt`, `E1/f25_output.txt`, `E1/f25_results.json`.

# F26 LOG (`FD-O1` + `FD-PB1`: spherical minimax frustration `Φ(S², N)` & Caspar–Klug viral capsids)

- **Producer:** Google Antigravity (Gemini)
- **Frozen preregistration commit / tag:** `ff3319d` / `prereg/F26` (2026-12-18)
- **Run 1 (`ff3319d`):** `rc = 101` (`0.009 s`) — failed `C0b` (`s5_star = 15.656451` vs `15.048077`) because `SP(h)` lower bound `0.15` clipped `h* < 0.15`. Archived verbatim at `E1/f26_run1_failed.txt`.
- **Addendum commit / tag:** `b61762a` / `prereg/F26-r1b` (`ADDENDUM.md` documents widening `SP(h)` bracket to `[0.0, 0.75]` and adding `sp_5(0.08)` seed; `PREREG.md` untouched).
- **Build command:**
  ```bash
  rustc --edition 2021 -O experiments/F26_spherical_frustration/E1/f26_sphere.rs -o /home/antigravity/red_team_work/f26_build/f26_sphere
  ```
- **Run 2 (`b61762a`):** `/home/antigravity/red_team_work/f26_build/f26_sphere > experiments/F26_spherical_frustration/E1/f26_output.txt 2>&1`
  `rc = 0`, wall time `55.509 s` (internal timer `55.50 s`).
- **Artifacts:** `ADDENDUM.md`, `E1/f26_run1_failed.txt`, `E1/CMD.txt`, `E1/f26_time.txt`, `E1/f26_output.txt`, `E1/f26_results.json`.

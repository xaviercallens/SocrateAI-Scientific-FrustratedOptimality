# F24 LOG (`FD-PQL3`: exact 2D & 3D quantum spin-liquid pair-distance zetas & diamond `J_1`–`J_2` minimax)

- **Producer:** Google Antigravity (Gemini)
- **Frozen preregistration commit / tag:** `0238fc2` / `prereg/F24` (2026-12-18)
- **Run 1 (`0238fc2`):** `rc = 1` (`3.453 s`) — failed `C0c` assertion at `n = 3` (missing factor `1/2` on `Z_BCC − 4^{-s} Z_SC`). Archived verbatim at `E1/f24_run1_failed.txt`.
- **Addendum commit / tag:** `c6d9d97` / `prereg/F24-r1b` (`ADDENDUM.md` documents the `1/2` fix; `PREREG.md` untouched).
- **Run 2 (`c6d9d97`):**
  ```bash
  /home/antigravity/red_team_work/venv/bin/python3 -I -B experiments/F24_spin_liquid_zeta/E1/f24_spin_liquid.py > experiments/F24_spin_liquid_zeta/E1/f24_output.txt 2>&1
  ```
  `rc = 0`, wall time `5.927 s` (internal timer `5.85 s`).
- **Artifacts:** `ADDENDUM.md`, `E1/f24_run1_failed.txt`, `E1/CMD.txt`, `E1/f24_time.txt`, `E1/f24_output.txt`, `E1/f24_results.json`.

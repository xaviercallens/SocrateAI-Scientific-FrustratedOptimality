# F21 LOG (`FD-M2`: classical Möbius twist `Z_L^(μ)` and squarefree `Z_L^(μ²)`)

- **Producer:** Google Antigravity (Gemini)
- **Frozen preregistration commit / tag:** `b90a075` / `prereg/F21` (2026-12-18)
- **Script:** `experiments/F21_mobius_twist/E1/f21_mobius.py` (unmodified after tag `prereg/F21`)
- **Python / Arb:** `/home/antigravity/red_team_work/venv/bin/python3` (`python-flint 0.9.0`, `ctx.prec = 256` bits; `200` bits for complex zero certification)
- **Run command:**
  ```bash
  /home/antigravity/red_team_work/venv/bin/python3 -I experiments/F21_mobius_twist/E1/f21_mobius.py > experiments/F21_mobius_twist/E1/f21_output.txt 2>&1
  ```
- **Note on first invocation:** An initial shell wrapper referencing `/usr/bin/time` exited with `rc=127` before launching Python (binary absent on this Ubuntu 24.04 container). Replaced with bash `date -u +%s.%N` timing without modifying the script.
- **Completed run:** `rc = 0`, wall time `75.267 s` (internal timer `75.05 s`).
- **Artifacts:** `E1/CMD.txt`, `E1/f21_time.txt`, `E1/f21_output.txt`, `E1/f21_results.json`.

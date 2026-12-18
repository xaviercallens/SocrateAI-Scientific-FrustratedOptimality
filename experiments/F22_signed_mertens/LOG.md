# F22 LOG (`FD-M1`: signed Mertens function `M_L(x)` of frustration)

- **Producer:** Google Antigravity (Gemini)
- **Frozen preregistration commit / tag:** `c5bc11e` / `prereg/F22` (2026-12-18)
- **Script:** `experiments/F22_signed_mertens/E1/f22_mertens.py` (unmodified after tag `prereg/F22`)
- **Python / Arb:** `/home/antigravity/red_team_work/venv/bin/python3` (`python-flint 0.9.0`, `ctx.prec = 256` bits for `M_L, S_L`; `200` bits for Perron residues)
- **Run command:**
  ```bash
  /home/antigravity/red_team_work/venv/bin/python3 -I -B experiments/F22_signed_mertens/E1/f22_mertens.py > experiments/F22_signed_mertens/E1/f22_output.txt 2>&1
  ```
- **Completed run:** `rc = 0`, wall time `32.887 s` (internal timer `32.65 s`).
- **Artifacts:** `E1/CMD.txt`, `E1/f22_time.txt`, `E1/f22_output.txt`, `E1/f22_results.json`.

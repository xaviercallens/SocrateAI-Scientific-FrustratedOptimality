# Directory rename note (2026-12-18)

Originally preregistered and executed as `experiments/F21_mobius_twist/` (frozen pre-run commit `b90a075`, result commit
`68280e8`, roadmap ID `FD-M2`) while `origin/main` was at `eb944f0`. Before push, a concurrent session pushed the
unrelated `experiments/F21_niemeier/` (untwisted Niemeier rebel zeros) and tag `prereg/F21` (`608217b`) to `main`.

To avoid label/tag collision without rewriting pre-run commit history:
- This directory was renamed to `experiments/F21b_mobius_twist/` (all frozen `PREREG.md`, `E1/f21_mobius.py`, outputs,
  and `RESULT.md` contents are bit-for-bit preserved; `E1/CMD.txt` updated to the new path; `f21_mobius.py` resolves its
  output path via `__file__`).
- The remote pre-run tag is `prereg/FD-M2` (pointing directly to the immutable pre-run commit `b90a075`), leaving
  `prereg/F21` exclusively to `experiments/F21_niemeier/`.

# Referee report on the article draft (cross-family)

- Reviewer: Gemini Carbon (High), run non-interactively through `agy` in an isolated worktree
  (`agora/agy/v2-article-review`), 21 Dec 2026, on commit 45858fd (`paper/article_charged_lattice_zeros.tex`).
- Files copied unchanged: `REPORT.md`, `independent_checks.py`, `independent_checks_output.txt`.
- Verdict: major revision, 19 findings. The producer (Claude) confirmed findings 1-8, 12, 14, 16 with independent commands
  (grep of the scripts, F29 zero lists, exact dominance recomputation in `experiments/F32_dominance/E2_exact`,
  `repro/torus_partition_check.py` on the five F33 NaCl certificates: all exact partitions), and verified
  the added bibliographic data (SS18 volume/pages, BM08, BST23) by web search. Proposed references that could not be
  checked (Bohr 1919, Cassels 1961, Langer 1931, Glasser-Zucker 1980) were not added.
- Not acted on: finding 19 (`.zenodo.json`/`CITATION.cff` still say 3.9.0) concerns repository metadata, left for the
  next release; finding 3.2 (remove "no human has checked" statements) — kept, because they are true.
- The corrected article (next commit) is NOT covered by this report.

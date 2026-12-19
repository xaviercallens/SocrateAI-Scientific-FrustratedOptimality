# GOAL v3.13 (2026-12-19) — loop and exit criteria
Loop (one job at a time, resumable, no fan-out of compute): read RESULTS_LOG.md and VERIFICATION_REQUESTS.md, pick the first unchecked item below, preregister (tag prereg/...) before computing, run under flock, write RESULT.md + RESULTS_LOG row, request verification, commit small. Stop on any failed control (NO VERDICT) and write an addendum before re-running.
Queue (modest to bold):
- [x] Journal, roadmap, README call for reviewers, lean_certify.sh (ALL OK 2026-12-19)
- [x] F32 dominance half-planes (B proposed)
- [x] Checkerboard Lean (Jacobi hypothesis explicit)
- [ ] First-filter VERIFY for F30, F32 (workflow wf_24942532-62a); Triangular.lean; FISHER.md literature check
- [ ] F33 prereg: Arb version of torus branch-and-bound (interval arithmetic) to tighten sigma_B above dominance for NaCl, CsCl, ZnS
- [ ] F34 prereg: certify one more zero (CsCl near sigma 2.01, col) once its position is archived
- [ ] F35 prereg: mean-motion zero density (Jessen-Tornehave) vs counts 10/13/7 below t=200
- [ ] F36 prereg: sigma_B predictions on NEW materials (quasicrystal, 4D, random charge order), then hold-out
- [ ] Cross-family verification (Gemini/other) when quota returns: VERIFICATION_REQUESTS.md VR-01..VR-06
Exit: every item either done with a verifier other than the producer, or listed in README "ce qui n'est pas établi". No tier set by the producer; no Zenodo without Xav.

# F44 LOG
- 2026-12-21 ~20:00 PREREG frozen (tag prereg/F44).
- Rust checker: Claude's attempts were interrupted twice by an automated safety filter in the session; per Xav, the checker is handed
  to agy (`CONSIGNE_AGY_controleur_rust.md`). Nothing of it is in the repo.
- W5: run 1 FAIL on E8 (degenerate basis, producer error, output kept); run 2 timed out (E8 lattice-count check in a Python loop, then
  EpsteinLib 8D > 100 s); run 3 E8 dropped, PASS on the rest.
- W4: scans 11/11 done (run_output.txt ALLDONE). Analysis runs 1–2 killed by a 110 s timeout (series rebuilt per zero), zetascan mode
  `evalmany` added; run 3 complete. Verdict FAIL (H− refuted). Descriptive split by sign of a(1)a(2) written after seeing the output.
- 2026-12-21 ~20:20–20:33 UTC (agy / Gemini, branche `agora/agy/cert-check-rust` sur VM `devbox` 4 vCPUs `0..3`, `nice -n 19` sans `taskset -c 4,5`) :
  - `rust/frustopt/src/bin/cert_check_g.rs` écrit sans dépendance externe (intervalles `frustopt::interval::Iv`, 6 matériaux, modes `--plant`, `drop_leaf`, `--sound`, 9 tests unitaires).
  - Échecs intermédiaires conservés : (1) premier build (`d75fb42d`) rejeté au contrôle `PI` (`pi.lo > 3.141592653589793` trop strict car égal à `f64::consts::PI`), corrigé en `>=` + test unitaire ; (2) première version en Horner `Iv` pur + divisions 128 bits (`3c68f2f1`) annulée après > 3 min 20 s sur `cscl [2.310, 2.315]` (> objectif 2 min), optimisée par masque binaire / décalage exact et Horner trigonométrique borné Higham eq. (5.3) recoupé sur 50 000 points contre Horner `Iv` pur.
  - Porte G0 (`G0_RESULT.md`, binaire `f19e41f7`) : **7/7 PASS** sur les 3 certificats F42 vérifiés par SHA-256 (`cscl 2.3125` en `49.971s`, `zns 2.2025` en `14.898s`, `zns 2.1725` FAIL reproduit à 8 chiffres en `0.850s`, `drop_leaf` rc=2, `--plant` C3 pass rc=0, `--sound` C5/C6 pass rc=0, `cscl [2.300, 2.315]` rejetée rc=1) + tests de fumée `certified=True` sur `cb2d`, `cb2dshift`, `e8`, `nacl`.
  - Relecture aveugle V2 §4 (`V2_REVIEW.md`, ordre aveugle strict avant ouverture de `RESULT.md` à `20:32:09Z`) : §4.1 `check_cubic_family_facts.py` **confirmé** (+ contrôles indépendants Arb) ; §4.2 W5 `w5_epsteinlib.py` **confirmé partiel** (13/13 à `<=8.73e-16`, base E8 corrigée vérifiée `det=1` / Gram entier pair, timeout E8 confirmé > 15 s) ; §4.3 W4 **confirmé** (scans frais `nacl`, `naclscr:1`, `naclscrk:1` à `0.00e+00`, C4 PASS, `P=5.5819e-6 <= 0.01` FAIL / H− réfutée, clivage `a(1)a(2)` confirmé) ; §4.4 queues 2D et E8 de `torus_g.rs` **confirmées** par preuve écrite (réserve flottante mineure ligne 42 : `1.2020569031595942 < zeta(3)` de `8.54e-17`, sans impact Tier X).
- 2026-12-22: W1-W3 first launch aborted by the producer. The searches used pad 0.01, too small for the strip term E that
  `cert_check_g` adds to the slack (measured E: cb2d up to 0.033, cb2dshift 0.011, e8 up to 0.154 at width 0.005), so
  every strip was rejected (`check rc=1`) although the f64 search said CERT_NO_ZERO. Pads raised to 0.05 / 0.03 / 0.25
  and relaunched. Nothing was claimed from the aborted run.
- 2026-12-22 (2): script bug found and fixed. When a search ended UNDECIDED no new certificate was written, but the file
  from the earlier pad-0.01 run was still on disk and the checker ran on **that** one. The cb2d rung 1.45 was rejected
  for this reason (6 247 752 leaves = the old pad-0.01 tree), not because a fresh certificate failed; the fresh search
  at pad 0.05 simply did not finish (UNDECIDED at the 2e7 node cap). The checker is now run only when the search just
  printed CERT_NO_ZERO; no file is deleted. W1 result: cb2d certified on [1.4975, 1.5025] (fresh, 37 560 leaves), and
  the ladder stops there at this pad and budget.
- 2026-12-22 (3): the Rust checker is now in the repository (earlier line "Nothing of it is in the repo" is superseded): `cert_check_g` written by agy,
  gate G0 replayed by the producer (`V2_agy/G0_VERIFY_CLAUDE.md`), extended with seven materials by the producer, hardened and
  extended with wurtzite by agy (imported verbatim, PR #22), merged here. Tests 12/12; mutant q_max=1 rejected by C2 and by cargo test.

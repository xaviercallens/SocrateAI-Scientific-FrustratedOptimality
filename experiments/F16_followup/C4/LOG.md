# C4 LOG

Compute discipline: `taskset -c 2,3 nice -n 10` + `ulimit -v 4000000` for every command. Single-threaded
(sharing cores 2,3 with tracks P and D tonight). No command ran over a few seconds; nothing detached.

| it | what | command (abbrev.) | result | errors |
|---|---|---|---|---|
| 1 | read PREREG.md, STRUCTURING_HYPOTHESIS.md, F12-H1 RESULT.md sec 5, F11 RESULT_E.md | `Read`/`cat` | got the rule, Gamma=31.556349186103986, and the 28-pair dataset location | none |
| 2 | extract the exact 28 (a,u) pairs from `F11_rust_phase/runs/family_v2.jsonl` (filter phases with a non-FCC/BCC/mcc name) | `python3 -I` one-liner | 28 pairs, a in {12,16,24,40} only | none |
| 3 | write FROZEN_RULE.md (functional form, Gamma, the 16 new (a,u) pairs) BEFORE any new Rust run | `Write` | done, timestamped | none |
| 4 | check the 16 chosen pairs against the full set of (a,u) pairs ever run in family_v2.jsonl (not just the 28 BCT ones) | `python3 -I` one-liner | 0 overlap (full dataset a in {2,6,12,16,24,40} only) | none |
| 5 | set up `rustrun/` (Cargo.toml with a path dependency on `rust/frustopt`, `src/bin/c4_test.rs`, independent small driver, does not modify `rust/frustopt`) | `Write` | compiles | none |
| 6 | `cargo build --release` (CARGO_TARGET_DIR -> scratch/target) | under ulimit -v 4000000 | built in 12.8 s, no memory issue | none |
| 7 | run the 16 frozen pairs, nrand=400 (same as F11's own `family` run), seed 77001 | `c4_test scratch/c4_out.jsonl 400 77001 ...` | 16/16 land on ground state "other" (BCT); 0.2-0.4 s each | none |
| 8 | write `score.py` (imports frozen `arcN`/`arcNs` from F12-H1 `common.py` unchanged; recomputes Gamma from the same closed form and asserts it matches 31.556349186103986; computes predicted c/a by sign-change root find on the arc, exactly as it08_partc.py's `solve()`) | `Write` | — | none |
| 9 | score the 16-point run | `python3 -I score.py scratch/c4_out.jsonl` | max relative error 0.000134 (a=14,u=0.9); max absolute error 0.000163; kill (>0.01) NOT triggered | none |
| 10 | independent re-solve check: same 5 hardest/edge pairs (near a_s threshold: a=13,14; and the extreme a=90) with a DIFFERENT seed (555333) and 3x the random starts (1200 vs 400) | `c4_test scratch/c4_verify.jsonl 1200 555333 ...` | same ground state "other" at every point, c/a identical to 6 decimals | none |
| 11 | score the verify run | `python3 -I score.py scratch/c4_verify.jsonl` | same errors, confirms it. no kill. | none |
| 12 | write RESULT.md | `Write` | this file | none |

12 iterations used (budget cap). No detached run was needed (every step finished in well under a minute).

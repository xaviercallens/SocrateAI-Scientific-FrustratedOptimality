# F50 RESULT — Arb re-certification of the window branch and bound W3 (2 Jan 2027, producer report)

Producer: Claude (Fable 5.2). **Not independently verified. No tier is set or promoted by this file.**
PREREG: `PREREG.md`, sha256 `cf317229…c4a3db`, commit `4103d8d`, pushed (PR 104) before any run. The tag
`prereg/F50` was **not** created (this session cannot push tags): the freeze is the commit and the sha256 only.
Not blind (see PREREG). No novelty: a hardening of Theorem W of F15-W.

## 1. Outcome
Every one of the 554 492 leaves of W3 was re-certified by Arb balls (128 bits) or exact rationals, and the leaves
tile the root box exactly. Kill not triggered. No leaf left open.

| kind | stored | re-certified | directly | after refinement |
|---|---|---|---|---|
| closed (Phi_a > Phi*(a) on A = [alo, 10.79296875]) | 311 248 | 311 248 | 291 573 | 19 675 (one of them only at cap 14) |
| infeasible (exact rationals) | 224 352 | 224 352 | 224 352 | 0 |
| kind 3 = near zone or S-ball (Arb chart tests) | 18 892 | 18 892 | 7 984 near + 10 640 S-ball | 268 |

Smallest certified closing margin of a node: 3.6e-9 (positive in Arb). Chunk time: 320 s in total.

## 2. Predictions
| | prediction | result | verdict |
|---|---|---|---|
| P1 | the seven counts of W3 reproduced | 1 108 983 / 311 248 / 224 352 / 18 892 / 10 657 / 1 675 / 554 492: identical | held |
| P2 | tiling exact | `runs/s2_tiling.txt`: TILING OK | held |
| P3 | infeasible: all, directly | 224 352 / 224 352 directly | held |
| P4 | closed: all; 6 % to 30 % refined; at most 50 above cap 10 | all; **6.32 %** refined; 1 leaf above cap 10 | held, at the lower edge of the range |
| P5 | near: all; at most 10 % split | all; 251 / 8 235 = 3.0 % (by subtraction, see 4) | held |
| P6 | S-ball: all; at most 20 % split | all; 17 / 10 657 = 0.16 % (by subtraction) | held |
| P7 | smallest margin positive and below 1e-6 | 3.6e-9 | held |

## 3. Controls
| control | result |
|---|---|
| positive: 1 000 leaves (every 472nd) of the T1 run [10.79296875, 11.79296875], re-dumped here with `frustopt_h` (counts equal to the F15-H line) | 1 000 / 1 000 pass |
| planted claim Phi >= Phi* + 0.5, last 2 000 closed leaves | 2 000 rejected |
| planted claim Phi >= Phi* + 0.001, same leaves | 2 000 rejected |
| S-ball radius 1/1024, last 2 000 kind-3 leaves | 2 000 rejected |
| wrong chart matrix (mcc basis), same leaves | 2 000 rejected |
| one leaf removed / one duplicated | tiling fails / tiling fails |
| mcc, FCC, BCC not called infeasible; arbleaf self-tests | 0 failure (`runs/selftest.txt`) |
| run-level facts (`f50_runlevel.py`) | all true (`runs/s3_runlevel.txt`) |

## 4. Deviations from the PREREG (all of them)
1. Machine: this cloud session (2 cores), not the owner's node; no `taskset -c 2,3`; two Python processes, one per
   half of the dump. The W3 re-run took 120 s here (1 405 s on the node), the Arb pass 5 minutes: the cost estimate
   "1.5 to 6 hours" was wrong by a factor of about 20. Toolchain: rustc 1.97.0, python-flint 0.9.0.
2. The dump is the F15-H dump unchanged (box + kind). It does **not** write the a-pieces of the 1 675 a-bisected
   leaves, and it does **not** separate near-zone from S-ball leaves. Neither is needed for soundness: the Arb
   checker bisects A itself, and a kind-3 leaf is accepted if every piece passes one of the two chart tests. The
   split percentages of P5 and P6 are obtained by subtraction from the Rust counts (8 235 and 10 657), assuming a
   leaf accepted directly by a test belongs to that test's kind.
3. Cap: 10, then 14 for the single leaf left (index 424 679, a box next to the BCC chart point); 24 was not needed.
4. Pilot: the first 2 000 leaves of each kind (as written) and, added, the last 2 000 of each kind, because the first
   ones are large easy boxes and contain no S-ball leaf.
5. Negative control 1 used 2 000 leaves, not 1 000. All were rejected at +0.001 too: those leaves have margins far
   below 0.001, so this control does not measure how tight the checker is on easy leaves.
6. `rerun` used no checkpoint and no `sample=`; the seven counts are unaffected.

## 5. Producer's reading (to be verified; not a tier)
With these runs the computational part of W3 rests on Arb and exact rationals instead of `interval.rs`. What it
still rests on, unchanged: Lemma W2s, the chart lemma, the T1 lemmas R, A1–A4 and the H4 lemmas ([C]); W1, the W2s
certificate and W4 ([B], not re-run here); Minkowski reduction ([L]); Arb as a library.

## 6. Not shown
- The S-ball checker (`f50_check.py`, `sball_ok`) is new producer code, read by nobody. Its U matrices are copied
  from `certa.rs`; soundness needs only that they are unimodular, which is checked exactly.
- The closed-leaf, infeasible and near tests are the F15-H code (verified accept_with_notes), used with another A
  and another a0; the same model family wrote the F15-H code and this file.
- Nothing at a = a_c, nothing beyond lattices, nothing in Lean. a_c is cited, not re-derived.
- The 45 MB leaf dump is not committed (sha256 in `runs/leaves_w3.sha256`); it is rebuilt by `runs/s1_rerun.sh`.

## 7. Replay
`cd frustopt_f50 && CARGO_TARGET_DIR=../scratch/target cargo build --release --bin cert_a`; `runs/s1_rerun.sh`;
`python3 -I ../F15_night/H/tiling.py scratch/leaves_w3.bin runs/s1_rerun.line`; `python3 -I f50_runlevel.py`;
`runs/s4_full.sh`; then `python3 -I f50_check.py scratch/leaves_w3.bin out.jsonl 424679 424680 maxdepth=14`.

Request: verification by agy (other model family), on a fresh clone, with its own controls.

# C4 result: out-of-sample test of the frozen Bain-selection rule

Producer report, 2026-12-16. Not yet verified by a second agent. Prereg: `../PREREG.md` section C4
(goal, route, metric, kill fixed there, before this run). Log: `LOG.md` (12 iterations, well under a
minute of CPU on cores 2,3). Tiers: [X] floating point (both the Rust solver and the scoring), [L]
cited (the frozen rule's source), [C] exact algebra for Gamma's closed form.

## 1. What was obtained

**Metric reached: max relative error in c/a = 0.000134 (16/16 new points), vs. kill threshold 0.01
and the original fit's own baseline residual of 0.0011 (absolute). Kill NOT triggered.** Tier [X]
throughout (float Rust solver, float arc-root scoring); no certification was attempted or claimed.

The frozen rule (copied unchanged from `experiments/F12_tropical/H1/RESULT.md` section (c), see
`FROZEN_RULE.md` for the exact text, written before any new computation):

    N*(t) - N(t) = log(u) / (pi*a - Gamma),   Gamma = 31.556349186103986...   (closed form, not refit)

t = c/a of the BCT ground state is the root of this equation on the arc t in [1, sqrt2].

16 new (a, u) pairs were chosen (`FROZEN_RULE.md`), a in {13,14,18,22,30,50,70,90} (8 values spanning
[12,100] as required, none a multiple of 4, none equal to {12,16,24,40} which is the full set of a
values ever used in the original 28-phase dataset), with u on both sides of 1 at each a. Checked by
script against `experiments/F11_rust_phase/runs/family_v2.jsonl` (all 66 records, not just the 28 BCT
ones): 0 overlap.

The 16 pairs were solved with `experiments/F16_followup/C4/rustrun/src/bin/c4_test.rs`, an
independent small driver (does not modify `rust/frustopt`) that calls the SAME library functions as
F11's own `phase_e.rs` `family` subcommand (`Potential::family(a, u*a^-1.5)`, `multistart_stats`,
400 random reduced starts + the FCC/BCC/mcc seeds). All 16 points converged to the BCT phase ("other")
as the unique lowest-energy phase found (0 failed starts; at a=13 and a=14, near the F11-E transition
a_s=13.75, FCC or BCC also appear as higher-energy local minima, exactly as F11-E's own table shows for
nearby a). So all 16 are valid tests of the rule (none skipped as "wrong phase").

Error table (full numbers in `LOG.md` it9/it11 output; here the two extremes):

| a | u | c/a (Rust ground state) | c/a (frozen rule) | relative error |
|---|---|---|---|---|
| 14 | 0.9 | 1.215462 | 1.215299 | 0.000134 (worst) |
| 90 | 4.5 | 1.171111 | 1.171116 | 0.00000 (best) |

Independent re-solve (iteration 10-11): the 2 nearest-threshold pairs (a=13,14) and the most extreme
pair (a=90) were re-run with a different seed and 3x the random starts (1200 vs 400): identical ground
state, c/a identical to 6 decimals. This is the "independent re-solve" the prereg's kill criterion asks
for, run pre-emptively even though no kill fired.

## 2. What is NOT shown

- This is a Tier X numerical test, not a proof. The Rust solver is a local multistart optimiser
  (saddle-free Newton + LLL); a true global ground state is not certified at any of the 16 points. The
  F11-E RESULT_E.md and this run both rely on the same method (float multistart, 400-1200 random
  starts), so a systematic blind spot of that method (a lattice the sampler never starts near) is not
  ruled out. The re-solve with 3x starts and a different seed found nothing new, which is evidence, not
  proof.
- The 16 points are NOT a random or adversarial sample: they were chosen by the producer (this agent),
  informed by the F11-E phase diagram's known transition at a_s=13.75 (to pick u-windows likely to land
  on the BCT phase). This is disclosed, not hidden: a hostile choice of (a, u) designed to break the
  rule was not attempted.
- Gamma's derivation (linearizing the two-shell energy stationarity at mcc) is itself Tier X
  (`F12_tropical/H1/RESULT.md` section 5): the frozen value is treated as a black box number here, its
  own derivation is not re-examined.
- The rule's domain requires pi*a > Gamma, i.e. a > 10.045; not tested below that (the prereg's own
  range starts at a=12).
- No claim about a in (100, infinity) or a < 12: outside the tested and prereg'd range.
- No novelty claim.

## 3. Reproduction

    cd experiments/F16_followup/C4
    export CARGO_TARGET_DIR=$(pwd)/scratch/target
    BIN=$(pwd)/scratch/target/release/c4_test
    ulimit -v 4000000
    taskset -c 2,3 nice -n 10 cargo build --release --manifest-path rustrun/Cargo.toml
    taskset -c 2,3 nice -n 10 $BIN scratch/c4_out.jsonl 400 77001 \
      13,0.93 13,1.07 14,0.90 14,1.10 18,0.85 18,1.15 22,0.75 22,1.30 \
      30,0.55 30,1.90 50,0.30 50,3.00 70,0.20 70,4.00 90,0.15 90,4.50
    taskset -c 2,3 nice -n 10 python3 -I score.py scratch/c4_out.jsonl
    # independent re-solve of the near-threshold / extreme points:
    taskset -c 2,3 nice -n 10 $BIN scratch/c4_verify.jsonl 1200 555333 13,0.93 13,1.07 14,0.90 14,1.10 90,0.15
    taskset -c 2,3 nice -n 10 python3 -I score.py scratch/c4_verify.jsonl

Large files (`scratch/target/`, build artifacts) are in `scratch/`, not committed. Nothing in this
track was committed or pushed, as instructed.

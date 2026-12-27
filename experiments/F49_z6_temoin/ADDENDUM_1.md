# F49 — addendum 1 (27 Dec 2026), frozen by tag `prereg/F49-a1` before the second torus run

Written after the first run of `E3/run_torus.sh` (output kept unchanged as `E3/torus_output_run1.txt`) and after
P1, P2, P3 were run (their outputs are not affected by this addendum). `PREREG.md` is not edited.

## Three faults of the producer, found in run 1
1. **Script fault (locale).** On this machine `LC_NUMERIC` is French, so `printf '%.4f' 3.90` fails with "invalid
   number". The certificate file name was therefore empty, and for all six searches of run 1 the script printed
   "wrote no certificate: not checked" although the certificates had been written. **No checker verdict exists for
   the ladder in run 1.** Not seen in the dry runs because none of them went through the script: the rule "one item
   end to end before the long run" was not followed. Fix: `export LC_ALL=C` at the top of the script.
2. **Wrong rough estimate in the PREREG.** The float searches quoted under "Dry runs already seen" were launched
   without the flags `smooth o2`, i.e. not with the registered settings: their slack counts every n between M and N.
   The sentence "3.70 cannot be certified at M = 13 whatever the node budget" is **withdrawn**: it is true only of
   that other mode. With the registered settings the f64 search of run 1 certifies all five rungs:

   | σ | nodes | smallest centre value | slack (pad 0.20 included) |
   |---|---|---|---|
   | 3.90 | 1 919 | 4.5189 | 0.8534 |
   | 3.85 | 3 751 | 4.1700 | 1.0103 |
   | 3.80 | 11 447 | 3.8054 | 1.2102 |
   | 3.75 | 34 551 | 3.2920 | 1.4672 |
   | 3.70 | 94 023 | 2.8286 | 1.8008 |

   (tier X: these are search lines, not checker verdicts.)

3. **Budget fault.** At the measured rate (2·10⁵ nodes in 95 s with the registered flags, M = 13) the cap of 2·10⁷
   nodes means 2.6 h for one undecided rung. Run 1 was **stopped by the producer** during P5(a), after about 40 min,
   before P5(b) and before the M = 19 part. Its output ends there.

## Seen before this addendum was frozen (tier X, not predictions)
Two probes with the registered flags and pad 0.20, cap 2·10⁵ nodes, made to measure the rate:
- σ = 3.4714: UNDECIDED, smallest centre value 4.7082 below the slack 5.4885;
- σ = 3.60: UNDECIDED, smallest centre value 2.8184 below the slack 2.8205.
And one item run end to end through the corrected script, in a scratch folder (the lesson of fault 1):
- σ = 3.90, pad 0.20: search CERT (1 919 nodes), checker certified=True, **worst lower bound 9.7·10⁻⁴**. So the pad
  of 0.20 is almost used up at the first rung (the strip term there is 0.046): lower rungs may be refused by the
  checker for lack of pad, which is not the floor of the method. Hence the pad rule below.

A centre value below the slack excludes a certificate **at any node budget**: the leaf containing that point has a
lower bound below zero however deep it is split. So 3.60 is already known to be out of reach at M = 13 with pad
0.20 (by 0.002: a smaller pad could change this; the strip term is at most 0.08, see the PREREG).

## Consequences
- **P4 stands as written and is now expected to be missed** (it predicted σ_c ∈ {3.75, 3.80} and 3.70 UNDECIDED). It
  will be reported as a miss if the checker confirms 3.70. The ladder of the PREREG ends at 3.70, so it can no longer
  measure the loss: it is extended.
- What still counts from run 1: the C3 lines (`--plant`, `drop_leaf`), which call the checker directly. The C4
  regression line of run 1 confirms the search half only (nodes = 106543, as archived).

## Second run (frozen here)
Script `E3/run_torus2.sh` (the registered `E3/run_torus.sh` is kept unchanged, with its fault). Same binaries (sha256
of the two sources printed at the top), `LC_ALL=C`, output `E3/torus_output_run2.txt`.
- C4 again (search and checker).
- Ladder at M = 13, N = 20000, smooth + o2, pad 0.20: the five rungs of the PREREG, now with the checker, then
  **3.65**. Cap **4·10⁶ nodes** for 3.65 (about 30 min) instead of 2·10⁷; the five others need far fewer.
- **Pad rule.** A rung whose search succeeds but whose certificate the checker refuses is repeated with pad 0.35,
  then 0.50; an UNDECIDED search is not repeated. The pad that was needed is reported with each rung.
- **Prediction P4′ (extension).** Extrapolating the table (the slack grows by a factor ≈ 1.21 per rung, the smallest
  centre value falls by ≈ 0.42 per rung) gives slack ≈ 2.2 against ≈ 2.4 at 3.65. So **σ_c ∈ {3.65, 3.70}**, loss
  σ_c − σ* ∈ [0.178, 0.229]. (3.60 is excluded by the probe above, so it is not a prediction.) This extrapolation
  was written before the end-to-end item above was seen; if the pad has to grow, σ_c may be higher, and the
  prediction is then a miss.
- C3 on every certificate that the checker accepts; P5(b) on every certificate of the ladder.
- **P5(a), restated.** The registered P5(a) (cap 2·10⁷) was not finished. It is replaced by the probe at σ = 3.4714
  with cap 2·10⁵, repeated in run 2: UNDECIDED with a centre value below the slack, which settles every budget.
- **Floor probes (tier X, no certification, no criterion).** Cap 2·10⁵ nodes, pad 0.20, at 3.65, 3.60, 3.55, 3.50 for
  M = 13 and M = 19: smallest centre value against slack. The "floor" of a setting is the smallest rung at which no
  centre value below the slack was found; it bounds from below what that setting could certify.
- **Dropped:** the secondary M = 19 certification ladder of the PREREG (hours at the measured rate). The M = 19
  floor probes replace it.

## Lesson (for `LL.md`, proposed)
A rough estimate quoted in a pre-registration must come from the command line of the registered run, flags included,
and the run script must be executed once end to end on one cheap item before freezing.

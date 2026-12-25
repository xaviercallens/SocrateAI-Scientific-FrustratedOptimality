# WENG6 — result (25 December 2026)

Producer: Claude Code (written with AI assistance). Protocol: `../PREREG_WENG6.md` and its three addenda, unchanged. Log,
failures and deviations: `LOG.md`. Ball arithmetic at 300 and 380 bits; zero counts are sampled, not certified: proposed
tier X. No tier is set. This is not a proof, and it is not presented as new.

## Verdicts, with the frozen criteria
| Prediction | Result | Verdict |
|---|---|---|
| **H6 (Xavier): the left edge converges to 1/sqrt2; the band still exists at T = 160 and 320** | no value of a in [0.68 ; 0.80] has all its zeros on the line at T = 160 (at least 6 off the line), nor at T = 320 (at least 52) | **REFUTED** (the band has disappeared) |
| Three outcomes of the second addendum; Xavier's bet of 23 December: "bande" | band gone at T = 160; confirmed at step 0.0005 on [0.700 ; 0.714], as the addendum requires (16 to 20 zeros off the line there) | **FONTE**; the bet "bande" is lost |
| H6b (Claude): the right edge recedes monotonically | no band left to have an edge | inconclusive by its own rule |
| H6c (Claude): d(20) in [0.792 ; 0.8165] | the window T = 20 holds 5 zeros, fewer than the 8 required | inconclusive by its own rule |

Claude's position recorded in the second addendum ("fonte par défaut") is the outcome observed; it was a position, not a
frozen prediction with criteria.

## Numbers (setting A, 92 values of a; `out/mainA_analysis.txt`)
| Window | zeros in the window | values of a with nothing off the line | off the line, smallest and largest over the grid |
|---|---|---|---|
| T = 20 | 5 | all of [0.68 ; 0.86] | 0 |
| T = 40 | 19 | [0.68 ; 0.794] | 0 to 2 |
| T = 80 | 53 or 54 | [0.706 ; 0.774] | 0 to 6 |
| T = 160 | 141 | none | 6 (a = 0.772 and 0.774) to 20 |
| T = 320 | 352 or 353 | none | 38 to 76 |
- Agreement with the earlier float rounds: g(80) = 0.706 (acquired: in [0.702 ; 0.710]); d(80) = 0.774 (acquired: about
  0.77); d(40) = 0.794 (acquired: about 0.792). Fine sweep: the left edge at T = 80 is between 0.7055 and 0.7060.
- At a = 2^(-1/2): 53 of 53 on the line at T = 80; 123 of 141 at T = 160; 282 of 352 at T = 320.
- Even at T = 320, 78 % to 89 % of the zeros are on the line for every a of the grid: most zeros stay on the line, a growing
  minority leaves it.

## Controls
- Evaluator against sums of incomplete gamma functions: relative gaps 5e-76 to 6e-69; a wrong dual lattice is detected.
- Counts of WENG5 at T = 80 reproduced exactly (five values of a).
- Lagarias–Suzuki witness: 0 off the line for T = 1 and T = 2 up to height 160, as their theorem says.
- Winding totals are integers to 4 decimals for all 92 x 5 windows; no negative or odd count off the line.
- Two settings (300 bits, 2000 nodes, delta = 0.35 — 380 bits, 2600 nodes, delta = 0.40, other panel orders; the second on
  20 values of a): **0 differing counts** over 20 x 5 windows; |F_a| agrees to 1.1e-13 at the sample heights.
- Weak points, stated: the largest phase step on a contour is 1.5 rad (below pi, but not small); setting A has 332 points
  of the line (of 1.47 million) whose ball contains zero; the second setting covers 20 of the 92 values of a; the counts are
  sampled. A missed pair of close zeros would lower an "off the line" count by 2; H6 would need at least three such misses
  at the best value of a and none was found by the refinement step.

## What this does not show
Nothing about the true Weng zeta function (this is a one-parameter slice with the measure dr/r); nothing beyond T = 320;
no explanation. With `../LITTERATURE_LS.md`: the rank-2 theorem of Lagarias and Suzuki has no counterpart observed here.

## Verification (25 December 2026, `../../verify_agy/REPORT.md`)
A verifier of another model family (agy, Gemini) recounted with its own code, on the four sides of a rectangle: 141/123/18
at a = 2^(-1/2), 141/127/14 at a = 0.74, 141/135/6 at a = 0.772 — the same counts — and exhibited two zeros off the line for
a = 2^(-1/2), near 0.8866 + 83.6999 i and 1.1389 + 96.5115 i. It corrected three numbers of this file (done above: 20 values
of a, not 19; the minimum 6 is reached at two values of a; the range of the control gaps). Not rechecked: T = 320, the other
89 values of a. No tier is set.

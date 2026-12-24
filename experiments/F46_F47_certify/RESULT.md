# F46/F47 stage B — interval-certified strips (22 Dec 2026)

Producer: Claude (Sonnet 5.5 / Opus 5.5 in this session). **Tier proposed: B (interval arithmetic), set by nobody.**
Checker: `cert_check_g` (agy) extended by the producer with seven materials; **those additions are producer code, V2 by agy
owed**, and agy's first V2 report already shows that the checker used here lacks its hardening (decoupled C2 q_max). The
bands below must be re-checked with agy's hardened binary before being relied on. Output: `certify_output.txt`,
certificate manifest `certs_sha256.txt` (certificates themselves kept out of git).

Each strip has width 0.005, centred on the search σ; the search was run **with a pad above the measured strip term**.

| structure | σ (strip centre) | dominance | pad | leaves | certified |
|---|---|---|---|---|---|
| cs = Z³ | 2.24 | 2.2895 | 0.04 | 2 510 | **yes** |
| bcc | 2.31 | 2.3615 | 0.04 | 277 992 | **yes** |
| fcc = D3 | 1.99 | 2.0422 | 0.07 | 75 650 | **yes** |
| perovskite, origin A | 2.45 | 2.5009 | 0.10 | 12 860 | **yes** |
| perovskite, origin O | 2.01 | 2.0638 | 0.23 | 33 458 | **yes** |
| perovskite, origin B | 1.97 | 2.0208 | 0.25 | 51 498 | **yes** |
| cuprite Cu₂O | 2.10 | 2.1536 | 0.10 | — | **no: search UNDECIDED** (2·10⁷ nodes, certified volume 6·10⁻⁵) |

So six of seven targets are certified, each 0.05 below its dominance threshold; the cuprite is the exception (see below). The uncharged lattices cs, bcc and fcc and the
charged perovskites all behave alike.

## The cuprite miss, and why it does not contradict the earlier f64 result
Without a pad the cuprite search at σ = 2.10 certified in 3 038 995 nodes (F47). With pad 0.10 it does not finish. The pad is
subtracted from the margin, and cuprite's margin at 2.10 is already thin (centre value 0.2612 against slack 0.2618). The pad
used here (0.10) was chosen with a safety factor of 1.7 on the bound 0.0592 for the strip term; a pad of 0.06 would suffice
for that bound. **Retried with pad 0.06 (`cuprite_retry_output.txt`): σ = 2.10 is still UNDECIDED** at the 2·10⁷ node cap (centre 0.2211
against slack 0.2218, certified volume 0.001), so the earlier pad-0 success at 2.10 did not survive a pad that covers the strip
term. **σ = 2.15 is certified** (strip [2.1475, 2.1525], 6 205 471 search nodes, 3 102 736 leaves, all first order, worst lower
bound 9.7·10⁻³, rc 0). But 2.15 is only 0.0036 below the cuprite dominance threshold 2.1536, so **the honest cuprite result
is: certified just below dominance, not 0.05 below it**, at this budget. The 2.10 target is not met.

## Limits
- Strips of width 0.005 at **one σ per structure**: not a half-plane. A half-plane needs a ladder of adjacent strips down to
  the dominance threshold, which F42 did for CsCl and ZnS and which is **not** done here.
- The checker's own V2 (agy) is in progress and found a hole in the C2 control that this binary has; see
  `experiments/F44_temoins/MATERIALS_ADDED.md` and agy's `REVIEW_MATERIALS.md` once published.

## Addendum, 23 Dec 2026: the cuprite conclusion above is wrong, and so is the reason given for the pads
Found by the cross-family review (`experiments/F47_cristaux_charges/V3_agy/REPORT.md`, `experiments/F46_non_charges/V3_agy/REPORT.md`) and
replayed by the producer on its own machine (`program/v3_review_claude_2026-12-23/`). The text above is left as written.

1. **"The 2.10 target is not met" is withdrawn.** The cuprite strip [2.0995, 2.1005] is certified: search with pad 0.00159,
   3 586 971 nodes, certificate SHA-256 `7d4659f2…d3f7`, then `cert_check_g`: 1 793 486 leaves, slack 0.1630812, worst lower bound
   3.72·10⁻⁷, rc 0. The strip [2.1225, 2.1275] (width 0.005, pad 0.0065, 419 602 leaves, rc 0) is certified too. Both replays give
   the verifier's hashes.
2. **Why the earlier attempts failed.** The pad was taken from the bound |a(n)| ≤ 2 r₃(n), which is far too large for cuprite. At
   σ = 2.10 the search without pad has slack 0.1618 and its smallest centre value is 0.1757, so any pad above 0.0139 can never
   certify, whatever the node budget. The pads tried (0.10, then 0.06) were both above that. The sentence "the earlier pad-0
   success at 2.10 did not survive a pad that covers the strip term" was a wrong reading of this.
3. **The stated rule for the pad is not sufficient in general.** The checker moves three terms from the centre of the strip to its
   left edge, not only the strip term E. For cs at 2.24 the bound on E is 0.0218 but the slack difference is 0.0282: a search with pad
   0.022 or 0.027 is rejected by the checker, pad 0.029 is accepted (`02_cs_pad_threshold.log`). The seven runs above passed
   because of the safety factor, not because of the rule.
4. **What stays limited.** The 2.10 strip has width 0.001, while the six other strips have width 0.005; a strip of width 0.005 at
   2.10 was not run to the node cap. These are isolated strips, not a half-plane. No tier is promoted.

## Addendum 2, 23 Dec 2026: cuprite at 2.10 on a strip of width 0.005
The limit stated in point 4 of the previous addendum is lifted. Strip [2.0975, 2.1025], search with pad 0.00741 (the verifier's value):
7 147 883 nodes, below the 2·10⁷ cap; certificate SHA-256 `9d338316…914b`; `cert_check_g`: 3 573 942 leaves, slack 0.1682787, worst lower
bound 3.92·10⁻⁸, rc 0 (`cuprite_210_width005_output.txt`). All seven structures now have a certified strip of width 0.005 centred 0.05
below their dominance threshold. This run is the producer's: it has not been replayed by the second family. Still isolated strips, not
a half-plane. `certify_with_measured_pad.sh` replaces the old rule for the pad (pad measured from the checker's own slack; 3 strips
tried, 3 certified, `measured_pad_output.txt`). No tier is promoted.

## Addendum 3, 23 Dec 2026: the width-0.005 cuprite strip replayed by the second family
`V3c_agy/REPORT.md`: search and check of [2.0975, 2.1025] replayed, same certificate hash and the same numbers, rc 0; the three terms of
the slack recomputed in Arb (variation 0.0064855 < pad 0.00741); a lower strip, a strip of width 0.010 and a deleted leaf are all
rejected. No tier is promoted.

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

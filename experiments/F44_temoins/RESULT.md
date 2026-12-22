# F44 — RESULT (partial: W4, W5; 21 Dec 2026)

Producer: Claude (Opus 5.5). PREREG `PREREG.md`, tag `prereg/F44` (sha256 de095f7c…), unchanged. **No tier set by the producer;
proposed tier X (float) for W4, X for W5.** Verification due: agy (V2, see `CONSIGNE_AGY_controleur_rust.md` §4), then Xav.
W1, W2, W3 (certified half-planes of the exact witnesses) are **not run**: they wait for the Rust checker (gate G0).

## W4 — scrambled NaCl (negative witness): **FAIL — H− refuted**
Output `E4/w4_output.txt` (script `E4/w4_analyse.py`, scans `E4/scans/`, zetascan sha256 of `src/main.rs` bc66f46f… at scan time;
the `evalmany` mode was added afterwards for the N = 400000 re-evaluation only).
- Control C4 (unscrambled NaCl, same settings): 7 zeros in bands k = 1, 4, 5, 8, 10, 11, 14 — **pass**.
- Scrambled, all shells, seeds 1–5 pooled: n = 29 zeros kept, x = 17 within ±0.1·T₂ of a multiple of T₂;
  P(Bin(29, 0.2) ≥ 17) = 5.6·10⁻⁶ ≤ 0.01 ⇒ by the preregistered criterion the alignment **does not disappear**: H− refuted.
- Variant keeping shells 1, 2 (descriptive, no criterion): n = 29, x = 25.

**Descriptive reading (written after seeing the output; not preregistered)** — `E4/w4_descriptive_output.txt`:
| seeds | sign of a(1)a(2) | zeros kept | within ±0.1 of kT₂ | within ±0.1 of (k+½)T₂ |
|---|---|---|---|---|
| 2, 4, 5 | opposite (as NaCl) | 19 | 17 | 0 |
| 1, 3 | equal | 10 | 0 | 10 |
The same split holds when the zeros dropped by the re-evaluation filter are counted too (35 → 30 / 0; 22 → 0 / 21).
So in this window the phase of the zeros follows the relative sign of the two first shells: opposite signs ⇒ near kT₂,
equal signs ⇒ near (k + ½)T₂, as the two-term beat rule of the instructions (§1.3) says. The scrambling of all the other
shells (including the 2^j chain 4, 8, 16, …) does not remove it. Consequence for the article's mechanism remark (r₃(4n) = r₃(n),
shells 2^j in phase): in this test it is **not needed** to produce the alignment; the first two shells suffice. Not written into
the article (Xav's decision). The equal-sign phase prediction should be tested on fresh data (F45).

Caveats: tier X (truncated series N = 10⁵, re-evaluated at 4·10⁵); the filter |Z| < 10⁻³ at N = 4·10⁵ dropped 42 float minima
(mostly at σ < 1.72, where truncation error is largest) — a weakness of the preregistered filter, not of the conclusion (see
sensitivity above); 5 seeds only; seeds 4 and 5 happen to give a(1), a(2) equal to NaCl's, so `naclscrk:4,5` = `naclscr:4,5`.

## W5 — EpsteinLib 0.6.2: **pass (NaCl, CsCl, ZnS, cb2d); E8 not compared**
Output `E5/w5_output.txt`. 13/13 comparisons agree to ≤ 8.7·10⁻¹⁶ relative (s = 0.5, 2, 3 for the three crystals; F22c Madelung
constants of CsCl and ZnS; cb2d closed form at s = 1.5, 3).
Deviations from the PREREG, stated: (1) the references at s = 2, 3 are theta–Mellin integrals in mpmath (dps 40), not direct sums
with a tail bound; their error is not rigorously bounded (agreement 10⁻¹⁶ with an independent library is the evidence);
(2) E8 not compared: EpsteinLib returned no value within 100 s for one 8-dimensional evaluation. A first run failed on E8 because
the producer's E8 basis was degenerate (`E5/w5_output_run1_bad_E8_basis.txt`); corrected before any verdict, then dropped for time.

## W1/W2, exact zeros by Rouché: **pass** (22 Dec 2026)
Output `E12/rouche_closed_output.txt` (script `E12/rouche_closed.py`). The Rouché lemma of the article, applied in Arb to the
closed forms, certifies exactly one simple zero in the disc of radius 10⁻⁸ around each of 1 + ikT₂ (cb2d) and 2 + ikT₂
(cb2dshift), k = 1, 2, 3 — six zeros whose position is known exactly — and **fails**, as it must, on a control centre
0.5 away from a zero, for both series. |Z(c)| comes out below 10⁻⁸⁷ at the true zeros. M is obtained here by one ball
evaluation on the square containing the disc, so no bound on Dirichlet coefficients is needed; this is the first check
of the article's Rouché machinery against zeros with an exact closed-form location.

## W1, W2, W3 — half-plane certificates of the exact witnesses (22 Dec 2026)
Output `E123/w123_output.txt`, script `E123/run_w123.sh`, certificate manifest `E123/certs_sha256.txt` (certificates kept out of git).
Search `torus_g` then interval check `cert_check_g` (agy; gate G0 passed and replayed by the producer) on strips of width 0.005,
searches run **with a pad above the strip term**. **Tier B proposed, set by nobody.** The checker used is the producer-extended
one without agy's C2 hardening; the witnesses use no producer-added material, so this does not affect them.

| witness | true threshold | predicted σ_c | certified strips (centre) | first undecided | σ_c | loss | prediction |
|---|---|---|---|---|---|---|---|
| W1 cb2d | 1 | [1.35, 1.50] | 1.50 | 1.45 | 1.50 | 0.50 | **hit, on the edge of the interval** |
| W3 E8 | 4 | [4.45, 4.60] | 4.60, 4.55, 4.50, 4.45 | 4.40 | 4.45 | 0.45 | **hit, on the edge of the interval** |
| W2 cb2dshift | 2 | [2.03, 2.15] | 2.15, 2.10, 2.05 | 2.03 | 2.05 | 0.05 | **hit** |

**W2 soundness, the test that matters (prediction W2(a) and W2(b) of the PREREG): both pass.** The cb2dshift series has zeros exactly on
σ = 2. (a) the float search at σ = 2.000 ends UNDECIDED, and its smallest centre value is **0.0006** against a slack of 0.17: the
search does see the zeros. (b) the three certificates (2.05, 2.10, 2.15) are each **refused** (rc 1) when asked to cover the strip
[1.995, 2.005] that contains σ = 2. A method that certified a strip containing a zero would be unsound; here it does not.

**Loss of the method**, from three structurally unrelated witnesses (2D checkerboard, 8D lattice with an Euler product, and a 2D
series whose zeros sit inside the convergence region): 0.50, 0.45 and 0.05 below the true threshold. The first two coincide to within
0.05 although dimensions and arithmetic differ; I make no claim beyond that observation.

**Method caveats.** A stale-certificate bug in the run script (an UNDECIDED search left an older file of the same name, which the checker
then rejected) produced a misleading rejection at cb2d 1.45; it is fixed, logged in `LOG.md` and `LL.md` (LL-38), and the rung is
reported as UNDECIDED, which is what a fresh search gives. σ_c are the lowest rungs of a ladder of step 0.05 and not minima.

## Not done
*(nothing outstanding for F44 W1–W5 apart from the producer-extended checker's V2, which agy has since delivered: see `V2_agy/`.)*

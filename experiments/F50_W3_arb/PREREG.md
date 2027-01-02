# F50 — Arb re-certification of the window branch and bound W3 (PREREG, 2 Jan 2027)

Producer: Claude (Fable 5.2), at the owner's request (plan item 2: "recontrôle en Arb de W3").
**No tier is set by the producer.** To be frozen by tag `prereg/F50` (created by the owner: this session cannot push
tags) and by `PREREG.sha256`, before any run of "Steps" below. Changes only by dated addenda.
**No computation was made for this file**: no dry run, no probe. Every number below is copied from a committed file.

## Question
Theorem W (F15-W, verified accept_with_notes on 15 Dec 2026): for every a in (a_c, 10.79296875] and every lattice L
of R^3 of covolume one, V_a(L) >= V_a(mcc), with equality only for mcc. Its branch and bound W3 is tier [B*]:
float64 outward-rounded intervals in Rust, audited in Arb on a sample only (1 500 boxes, 6 000 points, 0 violation,
smallest sampled margin 1.382e-4; `F15_night/W/audit/it10_audit_w3_output.txt`).
`STRUCTURING_HYPOTHESIS.md` C3 lists "Arb re-certification of W3" as open.

F50 asks: **can every stored leaf of W3 be re-certified by an independent arithmetic (Arb balls, exact rationals),
with an exact proof that the leaves tile the root box?** If yes, the computational part of W3 no longer depends on
`interval.rs`. This is a hardening of an accepted result. **No new statement, no novelty.**

## Existing material (searched before writing)
- `F15_night/W` (RESULT, LOG, VERIFY): W3 run = 1 108 983 boxes evaluated, 554 492 leaves = 311 248 closed (1 675 of
  them a-bisected) + 224 352 infeasible + 18 892 local (10 657 S-ball + 8 235 near zone), 0 failed, 0 open,
  covered 2^61/2^61. The verifier re-ran it with identical counts, in the same float64 arithmetic.
- `F15_night/H` (RESULT, VERIFY accept_with_notes): the same hardening for the eight F13-T1 runs and the F12-H4 far
  zone: leaf dump, exact tiling (`tiling.py`), run-level facts (`check_runlevel.py`), closed leaves (`arbleaf.py`,
  written from the lemma statements, no Rust called), infeasible leaves in exact rational inf-sup, near-zone chart
  test in Arb. 100 % on every run. Its RESULT says: "The window (a_c, 10.79296875) is untouched (track W)."
- Not covered by the F15-H tools: the **S-ball leaf type** (chart test into the 7 balls ||S||_F <= 1/128 around the
  1 BCC and 6 FCC reduced chart points) and the **a-bisection** of W3 (`asplit=6`). Both are new in `frustopt_w`.
- Literature: none searched; the question is internal (which arithmetic backs a stored certificate).

## Does the method apply? (assumptions checked by reading, not by running)
- Closed leaves: the T1 lemmas A2–A4 are stated for an a-interval A and a box; `arbleaf.py` implements them with its
  own bisection of the box and of A. W3 uses A = [alo, 10.79296875], alo = 11813725711446/2^40. ✔ expected to apply.
  Risk: near the BCC and FCC chart points the margin tends to 0 as a -> a_c; the ball bounds are looser than the
  Rust box-QP (F15-H: 5.9 % of closed leaves of the hardest run needed refinement). Some leaves may not close.
- Infeasible leaves: same Minkowski conditions as T1 (VERIFY: no other source file differs). ✔
- Near zone: H4 chart test with a0 = 10.744140625, |tau| <= 0.4, others <= 1, xi = 0.04: same test as F15-H with
  another a0. ✔
- S-ball leaves: **new checker to write**, from the statement only (H4 Lemmas 1 and 8 with C = B_rep^{-1};
  G = B_rep (I+K) B_rep^T; ||log(I+K)||_F <= k + k^2/(2(1-k)) with k an upper bound of ||K||_F; accept iff that bound
  is <= 1/128). An S-ball leaf proves the inequality only for a in (a_c, ahi], through W1 and Lemma W2s, which F50
  does not re-check.

## Steps
S1. Build `frustopt_w` with the F15-H leaf dump as the only change (diff archived). Re-run W3 with the options of
    `F15_night/W/runs/w3.sh`, threads = 1, writing every leaf (box, kind, and for a-bisected leaves the a-pieces).
S2. `tiling.py` (exact): the dumped leaves are the cells of a bisection tree of the root box.
S3. Run-level facts in Arb: alo is the stated dyadic and alo < a_c < ahi (a_c from the F9-H2 bracket); root box
    bounds; Rust `phistar(.).hi` above the Arb enclosure at alo and ahi; near-zone a0 <= alo.
S4. Closed leaves: `arbleaf.py` at 128 bits, cap 10 then 24; every comparison a certain Arb comparison.
S5. Infeasible leaves: exact rational inf-sup.
S6. Near-zone leaves: chart test in Arb.
S7. S-ball leaves: the new checker, Arb at 128 bits, splitting allowed (cap 10).
Hot loops are Arb through python-flint 0.9.0 (C underneath), as in F15-H; streamed, checkpointed, detached, cores 2,3
(`taskset -c 2,3 nice -n 10`, `ulimit -v 4000000`). Standard estimate of the cost: F15-H checked 472 439 leaves in
3 708 s; W3 has 554 492 leaves with smaller margins: **1.5 to 6 hours**. A pilot on the first 2 000 leaves of each
kind measures the rate before the full run; the pilot is reported, it is not a prediction.

## Metric
Per leaf kind, the fraction of stored leaves re-certified independently. Target: 100 % for the four kinds, with an
exact tiling.

## Predictions (frozen)
Standard estimate first: on the T1 run next to the window, F15-H closed 94.1 % of the closed leaves directly and
96.9 % of the near leaves directly, all the rest after refinement; all infeasible leaves directly.
- P1. S1 reproduces the seven counts above exactly. (If not: stop; the leaves are not those of the accepted run.)
- P2. Tiling exact.
- P3. Infeasible: 224 352 / 224 352, all directly.
- P4. Closed: 311 248 / 311 248; between 6 % and 30 % need refinement; at most 50 leaves need a cap above 10.
- P5. Near zone: 8 235 / 8 235; at most 10 % need splitting.
- P6. S-ball: 10 657 / 10 657; at most 20 % need splitting.
- P7. Smallest certified closing margin of a node: positive, below 1e-6.
P4–P7 have no theory behind their ranges; they are extrapolations from one neighbouring run.

## Controls (all run in the pilot and in the full run)
- Positive: 1 000 leaves of the T1 run [10.79296875, 11.79296875], already certified in F15-H, pass the F50 code.
- Negative 1: planted claims Phi >= Phi* + 0.5 and Phi* + 0.001 on 1 000 closed leaves: the first must be rejected
  on at least one leaf in ten; the number rejected by the second is reported.
- Negative 2 (S-ball, non-vacuity): with radius 1/1024 instead of 1/128, at least one stored S-ball leaf is
  rejected; with a wrong chart matrix (B_rep of mcc), all are rejected.
- Negative 3: one leaf removed from the dump: tiling fails. One leaf duplicated: tiling fails.
- Negative 4: the known feasible forms (mcc charts, FCC, BCC) are not called infeasible.
- Self-tests of `arbleaf.py` (G G^{-1} = I, det G = 1, finite differences) pass.

## Kill and outcomes
- A leaf that no test closes at cap 24: F50 is **not concluded** for that leaf; it is listed; W3 stays [B*]. Not a
  refutation of Theorem W.
- A point of the window where Arb certifies V_a(L) < V_a(mcc) for a lattice L not isometric to mcc: **kill** of
  Theorem W; stop, report to the owner, nothing else is run.
- All leaves re-certified: the producer's reading would be that the computational part of W3 rests on Arb and exact
  rationals. The tier stays as it is until a verifier of another model family has replayed F50 and the owner decides.

## Not blind
The producer has read F15-W RESULT and VERIFY (0 failed leaf, identical re-run, sampled Arb audit clean). The
outcome "100 %" is expected. The predictions that can fail are P4–P7 and the controls.

## What F50 will not show
- Lemma W2s, the chart lemma, the T1 lemmas R, A1–A4 and the H4 lemmas stay [C]; W1, W2s certificate and W4 are not
  re-run. Minkowski reduction stays [L].
- Arb (python-flint) is trusted as a library.
- Nothing at a = a_c. Nothing about non-lattice configurations. Nothing in Lean.
- The new S-ball checker is producer code, read by nobody yet.

## Roles
Producer: Claude. Verifier: agy (Gemini), on a fresh clone, with its own controls. Owner: tiers, tag, merge.
AI assistance: this file and all F50 code are written by an AI.

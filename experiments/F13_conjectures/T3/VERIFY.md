# F13-T3 independent verification (verifier != producer), 2026-12-15

Status: DONE (written incrementally). Scratch: /home/xavkal/.claude/jobs/f03577c1/tmp/f13_T3/ (verifier code).
Producer files are not modified.

## V0. Reproduction
- loc_float.py regenerated in verifier scratch: see below.
- loc_float.py 1/20 3/2 5/4 4e6 rerun in verifier scratch (cwd = scratch, so producer scratch untouched): closed,
  135 920 leaves, same code counts; npz2bin output is byte-identical to the producer's scratch/loc_tree.bin
  (sha256 baf7813e...). So the tree the certificate replays is the deterministic output of loc_float.py.
- ulemma.py 3/2 5/4 1/20: CERTIFIED, 42 (X,Y) boxes, 17 skipped, 15 060 direction boxes (37 s). Identical counts.
- loc_arb.py 1/20 3/2 5/4 (on the regenerated tree): CERTIFIED, 135 920 leaves, all hints confirmed, 0 repairs,
  0 failures, identical test counts (78 s).
- Planted fault ulemma.py ... 1/16 FAULT: FAILED at (X, Y) near (3/2, 3/2), as reported.

## V1. Line-by-line reading (code and proofs) - findings so far
- ulemma.py: adjugate and determinant of M (z = 1) checked by hand; q_j = (w^T adj w)(4 det)^(-2/3) correct
  (factor 1/4 from w/2 absorbed); forward AD over arb balls valid on the (X,Y) box x cone hull; the cone hull
  {s d: s in [0, eta], d in Wd} is inside the product box [0,eta]*Wd used; the MVT step is correct because the (i,j)
  is fixed per direction box and the gradient enclosure holds on the whole segment. Direction cover: 6 faces of
  |d|_inf = 1, splitting only free coordinates: covers the whole surface. (X,Y) skips are sound
  ((yh+1)^3 < sig3 xl yl implies the region condition fails on the whole box; yl > xh is outside Y <= X).
  ghat': tau brackets only move on certain arb comparisons (invariants hold); cell enclosures are g' on each tau
  cell, sparse-table range min/max of exact endpoints; below N1 the slope g'(tau1) lies in cell 1; above NF the
  value 0 is added. g' formula re-derived: g' = (N*/N)(tau-2)(2+tau)/((tau+1)(2tau-2)). Correct.
- loc_arb.py: Iv arithmetic rounds outward through .lower()/.upper() of exact-endpoint arbs; sq() correct;
  all tests are "for all points of the box" in the right direction: D > Dmcc (D.l), a > b (a.l > b.h),
  |c| > a/2 (|c|_lo > a.h/2), A_x < 1 (q.h < 1), domination: Darc(tau') <= D.l exactly-certain and
  R.h^3 < Garc(tau') D.l^2 with D.l >= 1/2 > 0 (so R^3 D^-2 <= R.h^3 D.l^-2 on the box); R_sym: d1 <= dmax <=
  Xmax dmin <= Xmax d3; the sum of the two smallest lower ends is <= d2 + d3; d1 d2 d3 <= product of upper ends;
  |o| <= eta dmin <= eta d3. Root box inclusions asserted in Arb. Leaves tile the root box by construction
  (shared IEEE midpoints, final assert no open box). M = K^T G K with K = C^-1 (C columns = frame): matches
  L = B Z^3 = (B C^-1)(C Z^3) = T D3.
- Lemma 1/2 of F12-H1 (input) re-read: the reduced-basis domain, A_x and R_y formulas used here are the ones
  stated and proved there.
- Proofs re-derived by hand: Lemma W (S = p + s/p, monotonicity in p, feasible interval [s/2, yhat], h increasing,
  s <= 2 and s >= s_BCC); its translation (g(s 4^-1/3) = S_arc(s) 4^-2/3, checked algebraically for N, numerically
  for N*); 3.3 (inequality chain phi(L) <= f_ij(M) uses N(L) <= p_i, ghat nonincreasing and ghat = g on
  [N1, NF] with N(L) in [m0, NF] (Gauss [L])); 3.5 (cases N < m0 -> mcc dominates; duality K D3 = BCC0,
  BCT(t)* = sqrt2 R^-1 BCT(sqrt2/t), t = c/a so tau -> 2/tau; incomparability from Darc' and dlog Garc').
  No error found. Nit: the summary phrase "on the FCO family N* <= g(N)" holds only under Lemma W's hypotheses
  (y <= 2z, s >= s_BCC); without y <= 2z the bound S <= S_arc(s) fails (verifier grid: S - S_arc up to 1.36).

## V2. Independent recomputation (verifier code in scratch/v/)
- vulemma.py (own U-lemma certificate: analytic gradients d(M^-1) = -M^-1 E M^-1, d det = det tr(M^-1 E), ball
  matrix inverse by arb_mat, own rigorous inversion of the arc map via exact N(tau)^3 = (2+tau)^3/(16 tau)
  comparisons, own direction cover): **CERTIFIED** on the same domain (1 <= Y <= X <= 3/2, (Y+1)^3 >= sig3 X Y,
  |U|_inf <= 1/20): 41 (X,Y) boxes, 17 816 direction boxes, 289 s. ghat' checked against finite differences.
  Control: the same code with one primal and one dual vector FAILS on [47/32, 3/2]^2.
- vleaf.py (own Arb leaf auditor: own tree reader, plain arb ball arithmetic, own adjugate of G for the dual norm,
  own tau' choice, own Gauss-Jordan C^-1, any test allowed, hint ignored, bisection up to depth 10):
  * exact volume check: the 135 920 leaves have total volume equal to the root box (exact rationals).
  * sample every 61st leaf (2 229 leaves): all closed after adding the factored form
    x^T G x = (x1 + t2 x2 + t3 x3)^2 + (x2,x3)[[a,c],[c,b]](x2,x3) (7 leaves with hint A_x needed it; naive ball
    evaluation of x^T G x is too wide there). 1 152 leaves needed my bisection (looser arithmetic), none failed.
  * control: with frame C1 removed, 27 of 56 sampled leaves hinted "R via C1" cannot be closed.
- vmisc.py: diag(x, x, z) on D3 is BCT(2z/x) (N, N* match the BCT formulas to 4e-16 at 41 tau); duality
  N*(tau) = N(2/tau); Lemma W on a 1500^2 grid: max (S - S_arc)/(x - y) = -1.3e-3 for x - y > 1e-3.
  * second sample, every 41st leaf from offset 20 (3 315 leaves): all closed, 0 failures (106 s).
  So about 5 500 of 135 920 leaves (4%) were re-proved by verifier code; the full replay is the producer's
  loc_arb.py, which I read line by line and reran (CERTIFIED).
- vsearch.py [X] (own N, N* by LLL + enumeration |k| <= 3, own g by brentq): phi = N* - g(N) for N >= m0.
  Arc perturbations (3 000 each, relative size 1e-1 .. 1e-4): max phi = -4.1e-2, -2.8e-3, -2.4e-4, -1.7e-5
  (scales linearly: first-order margin, as claimed). Nelder-Mead maximisation of phi (40 starts, 24 ending with
  N >= m0): best phi = -4.0e-6 at distance 9e-5 from the arc (norm-signature distance); 0 points with phi > 1e-9;
  0 points with phi > -1e-7 at distance > 1e-3 from the arc. No counterexample.

## V3. Verdict
**accept_with_notes.** Theorem C2(3) as stated in RESULT.md section 1 holds as a computer-assisted proof [B + C],
conditional on Gauss [L] (only N(L) <= N(FCC) is used) and on Lemmas 1-2 of F12-H1 (re-read, sound). Both
certificates reproduce bit for bit; the U-lemma is independently re-certified with different code and a different
gradient method; a 4% sample of the localisation leaves is independently re-proved; no counterexample in float
searches; kill not triggered. Metric f = 1.0 confirmed under the producer's operational reading.
Notes:
1. Preregistration deviations, disclosed by the producer and confirmed: (a) the local lemma is not a P-space tube
   lemma but U-lemma + Lemma W in FCC-frame metric coordinates; (b) the certified tree is a new tree, not F12 it12.
   The prereg metric names "tube lemmas"; f = 1.0 is with this substituted local lemma. Acceptable since the
   prereg goal (cover the arc with certified local + localisation) is met, but should be stated with f.
2. The localisation is independently audited only on a 4% sample (plus a full read and rerun of loc_arb.py);
   not a second full independent replay.
3. Wording: "on the FCO family N* <= g(N)" needs Lemma W's hypotheses (y <= 2z, s >= s_BCC); Gauss is cited as
   "unique maximiser" but only the bound N <= N(FCC) is used.
4. Not formalised; Gauss not re-proved; literature (Berge-Martinet, Conway-Sloane) not read: no novelty claim,
   as the producer says.
Verifier compute: about 25 min CPU on cores 2,3.

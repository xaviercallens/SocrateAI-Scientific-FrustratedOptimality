# VERIFY_global_code.md -- adversarial verification of the global run h4_global_t3e-4_fixed (cert2.py, t = 3e-4)

Verifier lens: CODE AND INDEPENDENT RECOMPUTATION. Date 2026-12-15. Scratch: /home/xavkal/.claude/jobs/f03577c1/tmp/vglob_code/
(written incrementally; sections appended as work proceeds)

## 0. Provenance
* cert2.py on disk == HEAD (git diff empty). Last commit touching it: bc621bc (F1/F2 fixes + checkpoint).
* cert2.py mtime 2026-12-14 22:54:32; the run log ends 00:13:20 after 4797 s, so the run started ~22:53:23, i.e. ~70 s
  BEFORE the last edit of cert2.py. The edit is stated to be comment-only; the pre-edit bytes are not recoverable, so this
  is NOT verifiable from the repository. Mitigation: multiprocessing on Linux forks, so the run used the in-memory pre-edit
  module; my replay (section 3) uses the current file and reproduces the run's per-level numbers (see there).

## 1. Coverage bookkeeping (from the run log and the final checkpoint)
Re-parsed all 36 'level' lines of runs/h4_global_t3e-4_fixed.log: for every level eval = closed + infeasible + split, and
eval(d) = 2 * split(d-1) for d >= 1 (no box lost or duplicated between levels); split(35) = 0; no 'resumed' line (single
uninterrupted run). Sum_d (closed_d + infeasible_d) * 2^(35-d) = 34 359 738 368 = 2^35 exactly; totals closed 546 059,
infeasible 429 349, evaluated 1 950 815 match the _out.json and the checkpoint 'leaves'. Bisection children [lo,mid],[mid,hi]
of dyadic doubles are exact (mid exact, widths >= 2^-30 >> underflow), each child has exactly half the parent's parameter
volume, so covered_numerator/2^Dm = 1 is a correct exact proof that the closed+infeasible leaves tile the root box (up to
shared faces, which are closed sets on both sides). failed = 0. **No discrepancy.**

## 2. Line-by-line code review (cert2.py @ 8161be49..., identical to HEAD)
Checked items (OK unless flagged):
* Parametrisation: c = N/D with N = 1 + a g23^2 + b g13^2 - 2 g12 g13 g23, D = ab - g12^2 is exactly det G = 1 solved for c
  (re-derived by cofactor expansion). Adjugate entries (order 11,22,33,12,13,23) re-derived: all six correct; adj G = G^-1
  because det = 1. m_z = (z1^2, z2^2, z3^2, 2z1z2, 2z1z3, 2z2z3) matches the entry order, so m_z.G = z^T G z.
* Jets: jmul/jinv second-order rules correct (incl. the i = j diagonal: 2 x_i y_i); PAIRS indexing consistent in
  hess_form (M[i][j] uses h[k] with k = PIDX(i,j)).
* Truncation (question "is the omitted-vector tail enclosed for every point?"): no tail is needed. f_Z(G) =
  log(1 + 2 sum_{z in Z} e^{-pi beta z^T G z}) <= log theta_G(beta) for EVERY G in the box because all omitted terms are
  positive; Z (chosen by a float threshold at the centre) is a fixed finite set and the SAME selG/selI is used in
  lse_point (centre value, gradient) and in hess_form (box Hessian). The Taylor-Lagrange identity is applied to the
  smooth function f_Z itself, so the float selection only affects tightness. Pool z in [-4,4]^3, one per +-pair, factor 2:
  correct.
* Taylor-Lagrange: Phi_lam = lam f_G + (1-lam) f_I is C^2 on the box once D > 0 on the box (checked in Arb before forms());
  gradient at the exact dyadic centre in Arb (point jets); Hessian bound M(xi) uses box jets. Chain rule
  Hess = (pi beta)^2 A^T Cov A + sum_k u_k Gpp_k correct for f = log(1 + sum w), with z = 0 (m = 0, weight 1/T) included.
* Covariance lemma: correct (min over c of a weighted sum of squares is monotone in the weights). Implementation: wlo
  exact points, the z=0 weight (1/Thi).lower included in Wsum but not in mu_lo/C (m = 0); dividing by Wl = lower(Wsum)
  only enlarges the subtracted PSD term mu mu^T/W, so it stays a Loewner lower bound. F2 fix (wl < 0 -> 0, Wl <= 0 -> inf
  matrix) is correct. es enclose exp(c1 q_z(p)) for all p in the box (mean value form of q_z on the box, exact centre).
* quad_lower: scaling M' = M w_i w_j/4 (exact dyadics); lambda_min(M) >= lambda_min(Mid) - ||R||_2 >= lambda_lb - max row
  sum(R) (R symmetric entrywise >= 0): correct. lam_lower: Arb LDL^T with certainly-positive pivots certifies Mid - lam I > 0
  (Sylvester); Gershgorin fallback now in Arb (F1 fix verified). Separable minimum: for |g| >= mu the exact minimum on
  [-1,1] is -|g| + mu/2, else -g^2/(2mu); both are decreasing in |g| so using |g|_upper is valid; when the Arb test
  'ga >= mu' is undecided the code takes -ga^2/(2mu), which is <= -ga + mu/2 always, so still valid.
  - MINOR (G1, not exploitable at this run's margins): the fallback branch (mu not certainly > 0) adds 5*mu/2. That is a
    valid lower bound of (mu/2)|delta|^2 only if mu <= 0. If the exact value of mu is > 0 but its Arb ball straddles 0 (radius
    ~1e-24 at prec 80) and some ga_j < mu, the bound overshoots by at most 5|mu|/2 ~ 1e-24. Fix: use min(mu, 0) in that branch.
    The over-estimate is <= ~1e-23 in absolute value, far below any plausible LB - t margin, but it is a formal hole.
* lam per box chosen by floats from {k/16}: any lam in [0,1] is valid (Phi_lam <= max(f_G, f_I)); lam is the exact dyadic arb(k)/16.
* t and logF rounding: logF = log(theta_FCC upper ball) used as a ball, comparison LB > t is 'certainly greater'. BUT
  CFG['t'] = arb(float(0.0003)) and the double 0.0003 = 3e-4 - 2.63e-20 (exact: 3/10^4 - 303/11529215046068469760000).
  - MINOR (G2): what is certified is F > double(3e-4) = 3e-4 - 2.6e-20 on every closed box, not F >= 3e-4. Either state
    "Phi_3 > 2.9999e-4" or use t as the next double above 3e-4 / an exact arb fraction. beta = double(1.327152) is fine
    (any fixed beta gives a valid lower bound since F = sup over alpha).
* theta_FCC: (th3^3 + th4^3)/2 with q = exp(-pi beta 2^-2/3) is theta of D3 rescaled to covolume 1 (D3 covolume 2, scale^2 =
  2^-2/3); tail bound q^{(N+1)^2}/(1-q^{2N+3}) valid; th4 tail symmetric. Upper ball used as m_alpha upper bound (m_alpha <=
  theta_FCC because FCC is admissible), and m_{1/beta} <= theta_BCC(1/beta) via Poisson: correct reduction to
  max(f_G, f_{G^-1}) - log theta_FCC(beta) (paper sec. lattices: theta_L(alpha) = alpha^{-d/2} theta_{L*}(1/alpha), c(alpha) = alpha^{-3/2}).
* Infeasibility prefilters, each checked against DOMAIN.md necessary conditions: b<a (hi[1]<lo[0]); g12>a/2, g13>a/2, g23>b/2,
  g23<-b/2 (exact dyadic comparisons, strict); a b^2 > 3.65 (needs b <= c and Minkowski II); minkowski3 (Arb 'certainly < 0');
  c < b (Arb, certain); a b c > 3.65 using lo0*lo1*c(box) (valid: if certainly > 3.65 then c > 0 and abc >= lo0 lo1 c).
  All are certain (Arb or exact) tests of NECESSARY conditions of the reduced domain, strict, so every point of an
  'infeasible' box violates a necessary condition. OK.
* Poisson 1-D closure: theta_G >= (beta a)^{-1/2}, theta_{G^-1} >= (beta (G^-1)_33)^{-1/2} with (G^-1)_33 = D = ab - g12^2 (det 1);
  ball comparisons certain on the box. OK. Start-of-run exclusion a < 0.65625 checked in Arb (log line 1: True).
* Domain (Tier L, not re-proved by me): root box bounds follow from DOMAIN.md items 1-6 (a <= (6/pi)^{2/3} = 1.5394 < 1.54297;
  b <= sqrt(3.65/0.65625) = 2.3584 < 2.375; |g23| <= 1.1792 < 1.1875; g12, g13 <= 0.7715 < 0.77344). Rechecked numerically.

## 3. Deterministic replay (current cert2.py, imported from a scratch copy, sha256 8161be49...)
Note on provenance (correction to section 0): Python 3.14 uses the 'forkserver' start method, so the run's workers imported
cert2.py from disk when the Pool was created (~22:53, before the 22:54:32 edit); my replay uses the current file.
* BFS replay of levels 0..19 (Pool(2), same chunking-independent per-box logic): per-level eval/closed/infeasible/split
  counts are IDENTICAL to the run log for all 20 levels (e.g. level 19: eval 29358 closed 687 infeasible 3385 split 25286).
  So the current file reproduces the run at least through level 19 (supports "logic identical").

## 4. Harvested boxes and independent point checks
Harvest: BFS replay levels 0-19 (terminals) + 600 random root-to-leaf descents from the level-20 frontier (both children
evaluated at each step, terminals of either kept) + full sub-tree BFS below 8 random depth-29 split boxes (reaching the
deepest level 35; no box below level 35 was ever split, consistent with the run's 'split 0' at level 35).
Selected 300 'closed' and 300 'infeasible' boxes (all deep ones kept), depth spread:
* closed: 17:18 18:9 19:7 20:58 21:38 22:38 23:15 24:13 25:39 26:13 27:8 28:7 29:1 30:16 31:3 32:1 33:5 35:11
  (295 closed by the Taylor/LDL test, 5 by the 1-D Poisson test)
* infeasible: 11:1 12:1 15:3 16:2 17:7 18:2 19:5 20:48 21:18 22:33 23:11 24:12 25:15 26:23 27:46 28:11 29:11 30:24 31:2
  32:7 33:4 34:3 35:11
Independent evaluator (indep.py, does not import cert2): own Gram construction, G^-1 by Arb arb_mat.inv (not the adjugate
formulas), theta lower bound = full sum over z in [-4,4]^3 (positive terms), theta upper bound = same + tail via a
certified lambda_min (own Arb LDL) and 1-D theta tails; theta_FCC by DIRECT summation over D3 points |x|_inf <= 8 scaled to
covolume 1, with a Z^3 tail bound (not the Jacobi product): theta_FCC in [1.06294433028601522411, +-3.6e-26], agrees with
cert2's ball [1.062944330286015 +-3.2e-16]. Sanity: F(m.c.c.) = 6.84544e-4 (Tier X value 6.8454e-4).
* CLOSED boxes: 32 corners + centre + 100 uniform random points each (39 900 points). Certified lower bound of
  F = max(log th_G, log th_G^-1) - log th_FCC_upper at every point: min over all = **8.955e-4** (depth-30 box, point
  (1.19659, 1.19336, 0.45923, 0.29004, -0.44531)); 0 points with F_low <= 3e-4. Poisson-closed boxes: min F_low 0.0734.
  Consistency: for all 295 Taylor-closed boxes cert2's LB(mid) <= my sampled minimum (0 violations), as soundness requires.
* INFEASIBLE boxes: 32 corners + centre + 1000 random points each (309 900 points), exact rational admissibility test
  (D > 0, c > 0, g12, g13 >= 0, a <= b <= c, and ALL Minkowski conditions f(v) >= g_kk for v in [-2,2]^3 with
  gcd(v_k..v_3) = 1): **0 admissible points**.

## 5. Adversarial point location (reduced points -> leaf of the deterministic tree)
1 500 random admissible (exactly reduced, rational test) points, 250 per family: uniform; a = b; g12 = a/2; g23 = -b/2;
Minkowski-3 equality a+b+2(-g13+g23-g12) = 0; g13 = a/2 (boundary families target the infeasibility tests), plus the FCC
reduced form. Each point was routed down the tree with cert2.process (both children followed when on a split face).
Result: **every point lies in at least one 'closed' leaf; 0 points reached an 'infeasible' leaf only** (leaf depths 12..35).
Min independent F_low over these points 9.199e-4 (the FCC point, = F(FCC) Tier X 9.199e-4).

## 6. Not done
* Independent interval re-certification of whole closed boxes on sub-boxes: not run (time budget). A first-order mean
  value bound on boxes of the run's size would need ~2^20 sub-boxes per deep box; only point sampling was done (section 4).
* The pre-edit bytes of cert2.py used by the run cannot be checked (section 0); the replay of levels 0-19 matches exactly.
* Domain reduction (Minkowski reduction, Minkowski II) stays Tier L as in DOMAIN.md.

## Verdict (code lens)
No refutation found. Coverage exact; all closure/infeasibility paths rigorous apart from two negligible formal points:
G1 (quad_lower fallback should use min(mu, 0); effect <= ~1e-23) and G2 (t is the double 3e-4 - 2.6e-20, so the
certified statement is Phi_3 > 3e-4 - 2.6e-20, i.e. state "Phi_3 > 2.99999e-4" or re-run with t rounded up).
Sampled independent minima: 8.955e-4 (closed boxes), 9.199e-4 (located reduced points), both well above 3e-4.

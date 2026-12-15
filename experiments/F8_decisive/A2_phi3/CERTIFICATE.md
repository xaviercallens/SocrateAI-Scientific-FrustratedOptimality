# CERTIFICATE A2 (partial, local) -- Phi_3 lower bound

## Result (honest summary)
* GLOBAL: **no t > 0 certified**. The global domain was NOT covered (84% / 72% of the root volume open after
  1.1e5 / 3.8e5 boxes, boxes doubling per level). The only global statement is the trivial Phi_3 >= 0.
* LOCAL [Tier B]: for every positive definite G, det G = 1, with reduced parameters
  p=(a,b,g12,g13,g23) in B = prod [m_i-h, m_i+h], m=(1.20710..., 1.20710..., 0.5, 0.5, -0.20710...) rounded to 2^-16
  (box contains the m.c.c. Gram), h=0.0234375 (exact bounds in runs/l_mcc_t6e-4_h02.json):
      max( log theta_G(beta), log theta_{G^-1}(beta) ) - log theta_FCC(beta) >= 6.0e-4,  beta = 1.327152 (exact double),
  and the same with 5.0e-4. Uncovered: everything outside B. 35 911 boxes (6.0e-4), 6 271 (5.0e-4), 45 s / 12 s on cores 2,3.
  This is a statement about the function F_S on B, it is NOT a bound on Phi_3 (the rest of the domain is open).
* t=6.8e-4 on B: not covered (open volume fraction 6.6e-4 of B after 5.2e5 boxes); t=6.84e-4: not covered.
  Tier X reference: F_S(mcc)=6.8454e-4 = min over 13 float starts (nm_float.py).

## What would be proved if the global cover closed (for completeness)
Phi_3 >= min_L max_{alpha in S}[...] >= t, via m_alpha <= theta_FCC(alpha) (FCC is a covolume-1 lattice) and
theta_{L*}(beta)=beta^{-3/2} theta_L(1/beta) [Tier L: Poisson summation / Gaussian self-duality], with BCC=FCC*, so
log theta_L(1/beta) - log theta_BCC(1/beta) = log theta_{L*}(beta) - log theta_FCC(beta). S={beta,1/beta}.

## Inequalities used by certify.py, with proofs
1. [Tier C] Convexity: G -> log sum_z exp(-pi beta z^T G z) is convex (log-sum-exp of linear maps). For finite Z,
   theta_G >= T_Z(G) (positive terms) and log T_Z(G) >= log T_Z(G0) + grad.(G-G0) for all G (tangent plane).
2. [Tier C] Mean value form: with H(p) = lam u.G(p) + (1-lam) v.adj(G(p)), lam dyadic in [0,1],
   H(p)-H(p0) in sum_j dH/dp_j(box)(p_j-p0_j) on the convex box where D=ab-g12^2>0; dH/dp_j enclosed by Arb balls
   (c=N/D, N=1+a g23^2+b g13^2-2 g12 g13 g23; adj entries bc-g23^2, ac-g13^2, D, g13 g23 - g12 c, g12 g23 - b g13,
   g12 g13 - a g23, partials coded in partials()). Since max(f_G,f_I) >= lam f_G+(1-lam) f_I the closing test is
   lam lG0+(1-lam) lI0 - log theta_FCC^up - sum_j |dH/dp_j|^up w_j/2 > t, an Arb ball comparison (certain only).
   The base point is the exact dyadic centre; integer vectors kept and lambda are chosen by floats (heuristic, any choice valid).
3. [Tier B] theta_FCC(beta)=(th3(q)^3+th4(q)^3)/2, q=exp(-pi beta 2^{-2/3}) (FCC covolume 1 = 2^{-1/3} D3);
   tail sum_{n>12} q^{n^2} <= q^{169}/(1-q^{27}) since (N+1+k)^2 >= (N+1)^2+k(2N+3); enclosed as [0,tail].
   theta_FCC^up = 1.062944330286015 (+-3.2e-16); log = 0.0610427276083...
4. [Tier C] Splitting: children [lo,mid],[mid,hi]; coverage checked by exact integer bookkeeping sum 2^{-depth}=1.
5. Not used in the local certificate but coded for the global attempt: 1D Poisson sum_k e^{-pi x k^2} = x^{-1/2} sum e^{-pi k^2/x} >= x^{-1/2},
   hence theta_L(beta) >= (beta a)^{-1/2} (primal) and theta_{L*}(beta) >= (beta D)^{-1/2} (dual, D=(G^-1)_33) [Tier C].
   Analytic exclusion a<0.65625: (1.327152*0.65625)^{-1/2}=1.0713 > theta_FCC e^t (checked in Arb at start of run).
6. Domain facts for the global attempt [Tier L, not independently verified]: a Minkowski-reduced basis in dim 3 realises the
   successive minima (van der Waerden; Nguyen-Stehle survey); Minkowski's second theorem lambda1 lambda2 lambda3 V3 <= 8 det
   gives abc <= (6/pi)^2 < 3.65; first theorem gives a <= (6/pi)^{2/3} < 1.543. Sign flips of e2,e3 give g12,g13 >= 0.
   Reduction inequalities |2g_ij| <= g_ii, a<=b<=c, a+b+2(s1 g13+s2 g23+s1 s2 g12) >= 0. The local certificate does not use these.
   Note: the task's "abc <= 2 det" was NOT used (could not verify the statement); it is true at FCC with equality.

## Controls
* Positive: local t=5e-4 and 6e-4 covered (above). FCC/BCC consistency (Tier X, explore_float.py): F(FCC)=F(BCC)=9.199e-4 at
  beta=1.327152 (F7 sup over alpha: 9.511e-4, consistent); F(mcc)=6.8454e-4 (F7: 6.8454e-4 at 1.327).
* Negative: t=1e-3 on the m.c.c. box: not covered (98.6% open after 65k boxes, as required since F_S(mcc)<1e-3).

## Reproduce
cd experiments/F8_decisive/A2_phi3; taskset -c 2,3 /mnt/data/xdev-cache/venv-arb/bin/python -I certify.py runs/l_mcc_t6e-4_h02.json out.json
Files: certify.py (certifier), runs/*.json (configs), runs/*.log, runs/*_out.json (stats). planner.py, explore_float.py,
nm_float.py: Tier X heuristics only, not part of any certificate.
Caveat: float arithmetic only picks vectors/lambda/splits; vector pool |z_i|<=4 and cut 1e-10 are lower-bound choices (truncation is valid).

## Addendum 2026-12-14 evening: cert2.py (second-order certifier)
* GLOBAL: still **none** (only Phi_3 >= 0). Best global attempt: t=6.8e-4, 'width' split, 53 097 boxes, 5.6e-2 of root volume uncovered (runs/h2e_g_split_width*).
* LOCAL [Tier B, same meaning as above, not a Phi_3 bound]: F_S >= 6.84e-4 on the box mcc +-0.0234 (46 371 boxes; runs/h2e_l_6.84e-4.*; Tier X min is 6.8454e-4), and >= 6e-4 with 7 181 boxes.
* Method/lemmas: docstring of cert2.py (Loewner lower covariance bound, Taylor-Lagrange, LDL certificate) [Tier C, derived here, sampled soundness test only, no independent verifier yet].
* Controls: negative t=6.9e-4 (box with F_min 6.845e-4) stays open; planted fault (comparator lowered by 2e-4) wrongly closes t=6.9e-4 -> control is sensitive.
* Domain reduction: DOMAIN.md (Tier L citations: Minkowski/Seeber reduction, Minkowski's second theorem; not machine checked).


## Re-run with the fixed certifier (2026-12-14)
After the verifier findings F1/F2 (VERIFY_cert2.md) were fixed in cert2.py, the LOCAL statement F_S >= 6.84e-4 on the box mcc +-0.0234 was re-run: complete, 46 371 boxes, 23 186 closed, 0 failed (runs/fix_local_6.84e-4.*), identical to the earlier run. Controls re-run: planted fault closes (2 527 boxes), tight negative t = 6.9e-4 stays open. Global status unchanged: no global t certified (run at t = 3e-4 in progress).

## GLOBAL CERTIFICATE (2026-12-15): Phi_3 > 3e-4  [Tier B, computer-assisted; domain lemmas Tier L]
Statement. For every 3D lattice L of covolume one, max(log theta_L(beta), log theta_{L*}(beta)) - log theta_FCC(beta) > 3/10^4
at beta = 1.327152 (exact double). Since m_beta <= theta_FCC(beta) and theta_L(1/beta) = beta^{3/2} theta_{L*}(beta),
Phi_3 > 3e-4 for every scale window containing beta and 1/beta (in particular [1/8, 8] and (0, inf)).
Run: runs/h5_global_t3e-4_exact.{json,log,_out.json}; cert2.py sha256 df5d4de4918ca93db281423101c39be0abda9784e38268d87a6be15be716cb0a
(stored in the output, equal to the committed file); threshold exact rational 3/10000; complete cover 2^35/2^35,
1 950 815 boxes (546 059 closed, 429 349 outside the reduced domain), 0 failed, 4 613 s on 2 cores.
Verification: VERIFY_global_math.md and VERIFY_global_code.md (both accept_with_notes) on the identical-count run of row 22;
their notes G1-G3 were fixed before this run. Cited, not machine-checked: Minkowski reduction in dimension 3 and
Minkowski's second theorem (DOMAIN.md). Not claimed: where Phi_3 is attained (m.c.c. value 6.845e-4 is Tier X).

# H3 independent verification (adversarial), 2026-12-14

Verifier: independent agent, post-crash. Producer files not modified. Scratch: /home/xavkal/.claude/jobs/f03577c1/tmp/h3verify/

## 0. Status
- [x] Read HYPOTHESES.md H3, RESULT.md, LOG.md
- [ ] Read code
- [ ] Re-runs (zk 12, 16, summary, v3_root)
- [ ] Verdict

## 1. Code read (zk.py, summary.py, v3_root.py, theta_extremal.py, torus_x.py) — proof-step audit
- Euler factor: L(Delta_k,s)/(zeta(s)zeta(s-k+1)) at s = u+k-1 gives g_p(X) = (1-eX)(1-X)/(1-tau e X + e X^2), e = p^-(k-1). Re-derived by hand: correct (p^{k-1-2s} = e p^{-2u}).
- 1 - tau e X + e X^2 = (1-alpha e X)(1-beta e X) since alpha beta e^2 = e; so log g_p = -sum_j C_j X^j with C_j = (1+e^j-e^j t_j)/j >= (1-e^{j/2})^2/j > 0 (Deligne). Matches Cj_list (asserted num > 0 on exact integers). Hence |l_p| <= m_p, M monotone: correct.
- Exclusion logic: branch condition m_2+M < 2pi at 1.8 (and monotone) forces winding 0; then |l_2| <= M; P2 gives |l_2| >= A; A > M contradiction. Inequality directions checked: correct.
- P2 truncation: C_j Y^j <= rho^j/j with rho=(1+sqrt e)^2 Y (binomial bound (1+x)^{2j} >= 1+2x^j+x^{2j}); pair tail <= m_2 sum_{k>K} k rho^k <= m_2 (K+1) rho^{K+1}/(1-rho)^2, divided by Y^3 in code: correct. B decreasing in Y (all terms incl. tail increasing in Y), so B(1.8)>0 covers u>=1.8: correct.
- Cover: A enclosed over the ball [a,b], M(a).upper() used since M non-increasing: correct.
- Range to infinity: A >= 2C_1Y - m_2 (A + m_2 = 2 sum_{j odd} C_j Y^j); (2C_1Y-m_2)/Y non-decreasing and M/Y non-increasing (terms (2/p^j)^u, p>=3): correct.
- L(Delta_k) tail: Deligne + d(n) <= 2 sqrt n, integral comparison with s lower end: correct and rigorous.
- Krawczyk: Y float approx inverse (allowed), F(m) and J(X) in Arb, contains_interior: correct form. Principal log branch: g_2 near +(1+Y), far from cut; acb would blow up (fail, not falsely pass) if a cut were crossed.
- Krawczyk solves l_2+l_3+sum_{p>=5} log g_p(p^-u) = 0, i.e. G = 1 at a torus point: correct; Kronecker + Hurwitz pass is standard (Bohr) and as in F8.
- theta = E_k - c_k Delta_k with c_k = -2k/B_k > 0 for k = 0 mod 4; Dirichlet series of sigma_{k-1} is zeta(s)zeta(s-k+1): correct. E_{k-12} constants (240, -504, 480, -264, -24) correct.
- u_inf equation: torus point z_2=-1, z_p=+1 in 1/zeta gives zeta(u)(2^u-1) = 2^u+1: correct. v_3 equation: with z_3=-1 the z_2 = +-1 cases give the same equation (checked by hand): correct.

## 2. Re-runs (scratch copies, byte-identical zk.py sha256 cf39da8b...)
- zk.py 16 (28 s): output identical to producer out_16.txt except timing lines; u_low = 1.947412682178043880379777945417686387871, u_up = 1.947412682178043880379787953818739484112; P2 B(1.8) = 0.0142459855; 126 boxes; all 6 controls as expected. CONFIRMED.
- v3_root.py: root in [2.5646399669830400678898200874489, ...495], identical. CONFIRMED.
- Independent cross-check (different code path, mpmath 50 digits, tau_k by naive q-product of q prod(1-q^m)^24 times E_{k-12}, no Arb, NT = 400 terms), root of L(Delta_k,s) g_2(-Y)/g_2(Y) = zeta(s) zeta(u):
  k=16 1.94741268217804388037978812, k=18 1.93573402992626663074594840, k=20 1.94102714496076883371947961, k=22 1.93995772886199552156304099, k=26 1.94010021561618553951139023, inf 1.94010168374362528601746939, k=12 1.926341700473371443153 (NT=400 truncation ~1e-19 for k=12; for k=16 the 1.7e-22 excess over u_up is also truncation, NT=2500 rerun pending).
  Agreement with the certified brackets to 21-23 digits; metric 0.531323206636698313 (truncation-limited) vs certified 0.53132320663669831994. Tau_k(2), tau_k(3) independently: -24/252, 216/-3348, -528/-4284, 456/50652, -288/-128844, -48/-195804.
- mpmath rerun with NT = 2500 terms: k=12 1.92634170047337144332771591, k=16 1.947412682178043880379787947, both INSIDE the certified brackets (near u_up, as expected since u_up sits 1e-27 above the root of h); metric 0.53132320663669831994 (all 20 digits match). The earlier NT=400 deviations were truncation. CONFIRMED.
- First-order constant Y/h_inf'(u_inf) = 1.0900102 (mpmath numeric derivative): CONFIRMED; ratios 1.17419, 1.10911, 1.06405, 1.02630 reproduced.
- Negative control tau_16(2) -> 217: producer bracket 1.9474463836024087497910...; it differs from u_16 at the 5th decimal as stated. Note: this is a sensitivity check, not a control that "must fail" (the perturbed series still satisfies Deligne at p=2, so the whole proof remains valid for it); labelling it "negative control" is slightly generous.

## 3. Literature check (arXiv:1107.5134, full text read via alphaXiv this session)
- Theorem 4.1 (Arias de Reyna, van de Lune): sup{Re s : zeta(s)=1} is the unique root sigma>1 of zeta(sigma) = (2^sigma+1)/(2^sigma-1); value 1.94010 16837 43625 28601 74693 90525 54887... CONFIRMED; it lies in the producer's bracket [..017459383.., ..017469392..] (by 1.3e-27 below u_up). The prior-art attribution in RESULT.md is accurate and honest.
- Additional point not in RESULT.md: the same paper, Section 7, already applies the "one factor westward, the rest eastward" trick to Dirichlet L-functions and says "This kind of trick also works in the general case". The degree-2 (Hecke) case needs the P2-type lemma, which is the actual content here, but the novelty discussion should cite Section 7 as the closest prior method, not only "Bombieri-Mueller / Righetti style".
- zk.py 12 rerun (about 3.5 min wall): output identical to producer out_12.txt (P2 B(1.8)=0.0152189, 127 boxes, Krawczyk e=2..23, all controls as expected; u_low 1.926341700473371443327706094335325..., u_up ...716111137431...). CONFIRMED.
- summary.py rerun on my zk_12/zk_16 plus the producer's zk_18/20/22/26/inf: out_summary.txt and summary.json byte-identical to the producer's. Metric 0.53132320663669831994 +/- 1.56e-21, certified u_16 > u_inf + 1e-3, k=12 bracket contains the F8 bracket. CONFIRMED.
- theta_extremal.py 5000: asserts pass (x = (-1440,125280), (-2160,965520,-27302400); a(3)=52416000, a(4)=39007332000, a(4)=6218175600). CONFIRMED (to n=5000 only; 50000 not re-run).

## 4. Adversarial probe of the Tier X part (c)
torus_x.py fixes z_p = +1 for p > 13. In rank 72 and T_4 the optimum is not a sign pattern and the angles for p = 5..13 are all about equal (0.277), which suggests the optimiser wants to rotate the primes above 13 too. My probe (t4more.py, scratch, same N = 20000, primes up to 31 free, SLSQP from the producer's optimum):
  T_4: 3.10101 -> 3.10828;  rank 72: 3.09396 -> 3.10099 (common angle 0.849 resp. 5.454 for p = 5..31).
So the rank-72 and T_4 "sup" values are NOT converged in the number of free primes; they are lower bounds on a subtorus and moved by +0.007 when 5 more primes were freed. This does not change kill (c) (rank 48 only, sign-pattern optimum) nor the T_4 - rank72 gap (0.0073 vs 0.0071), nor the direction of (sigma*-n/2)/n at n = 72 (0.0291 -> 0.0292). RESULT.md section 3 says "a higher zero elsewhere on the torus is not excluded", which covers this in principle, but the table should say the rank 72 / T_4 values are subtorus lower bounds with a demonstrated upward drift.

## 5. Kill statement and claims audit
- Kill (b) honestly reported: the clause "u_16, u_20 both between u_12 and u_inf + 1e-3" fails because u_16 - u_inf = +0.00731 is certified (u_20 alone passes). RESULT, LOG and summary.py agree. The metric m < 1 held, and RESULT does not use that to soften the kill. The added observation (sign of u_k - u_inf = sign of tau_k(2), six weights) is correctly labelled as observation, the first-order law as Tier X, and "k -> infinity has no meaning (only six weights with dim S_k = 1)" is correct (k = 12,16,18,20,22,26; lattices only k = 0 mod 4).
- (a) survives: proof steps re-derived (section 1), numbers reproduced, independent mpmath roots agree. The P2 margin (B about 0.014 to 0.015) is small but certified and monotone in u.
- (c): the hypothesis's consequence "(sigma*-n/2)/n NOT decreasing" is actually contradicted by the Tier X numbers (0.0386 [B], 0.0325, 0.0291 [X]); RESULT says "not supported". Wording could be "contradicted at Tier X", but the facts are reported, not hidden. Kill (c) threshold (0.1) is loose and both sides come from the same truncated optimiser; the result is honest as Tier X only.
- Novelty: RESULT does not claim novelty (Section 4 "novelty NOT established"). Prior art for u_inf is correctly cited and digits confirmed. Gap: Section 7 of the same paper (generalisation of the trick to L-functions) is not mentioned.
- Lattice existence in ranks 32/40/48/72 taken from memory: disclosed; statement (a) is conditional and does not need it.
- Minor: "negative control" tau_16(2) -> 217 is a sensitivity check, not a control that must fail.
- Minor: bracket width 1e-23 is set by EMAX = 23 (F8 went to 39 digits); not an error.

## 6. Verdict: ACCEPT WITH NOTES
Surviving after the kill: (a) certified for ranks 32 and 40 (Tier B+C, conditional on rootless), u_inf = known (prior art, positive control), metric m = 0.5313... < 1 certified, kill (b) correctly triggered and reported; (c) Tier X only, with the rank-72/T_4 numbers being non-converged subtorus lower bounds (+0.007 drift found here).

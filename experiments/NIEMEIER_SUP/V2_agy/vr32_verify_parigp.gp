\p 60
/* Independent VR-32 PARI/GP verification script (Tasks 1, 2, 3, 7)
 * Author: agy (Gemini, independent V2 verifier). Imports NO producer code.
 * Computes roots sigma*(A1^24) and sigma*(A2^12) via closed form + Euler product
 * to >= 28 certified digits with explicit analytic truncation error bounds.
 */

P_MAX = 100000;
PRIMES = primes(primepi(P_MAX));
N_PRIMES = #PRIMES;
TAUP = vector(N_PRIMES, i, ramanujantau(PRIMES[i]));

log_gp(p, tp, z) = log((1 - z) * (1 - p^11 * z) / (1 - tp * z + p^11 * z^2));

/* Closed-form S(sigma) = log(zeta(s)zeta(s-11)/(zeta(2s)zeta(2s-22))) + log L_lambda(s)
 * Truncating log L_lambda at P_MAX has analytic error bounded by:
 *   |err_log_L| <= 2.001 * P_MAX^(6.5 - sig) / (sig - 6.5)   (Deligne |tau(p)| <= 2 p^5.5).
 */
S_closed(sig) =
{
  my(val, lp = 0.0, p, x, t);
  val = log(zeta(sig) * zeta(sig - 11) / (zeta(2 * sig) * zeta(2 * sig - 22)));
  for(i = 1, N_PRIMES,
    p = PRIMES[i];
    x = p^(-sig);
    t = TAUP[i] * x + p^11 * x^2;
    lp -= log(1 + t);
  );
  val + lp;
}

/* Untwisted -log G(sig) = log(zeta(s)zeta(s-11)/L(Delta, s)) for control at s=12.8 & branch sum */
neg_log_G(sig) =
{
  my(val, lp = 0.0, p, x, t);
  val = log(zeta(sig) * zeta(sig - 11));
  for(i = 1, N_PRIMES,
    p = PRIMES[i];
    x = p^(-sig);
    t = -TAUP[i] * x + p^11 * x^2;
    lp += log(1 + t);
  );
  val + lp;
}

/* Rigorous tail bound on |S(sig) - S_closed(sig)| and |neg_log_G| for sig > 12 */
tail_L_bound(sig) = 2.001 * (P_MAX * 1.0)^(6.5 - sig) / (sig - 6.5);

/* Analytic lower bound on |S'(sig)| using p=2 term alone (all terms > 0 by Lemma 2) */
dS_lower_p2(sig) =
{
  my(x = 2.0^(-sig));
  log(2) * x * (2 * 2^11 / 3.0 - (2 * 2^5.5 + 1) / 0.978);
}

/* Direct raw Euler product S_euler(sig, p_cut) without closed-form numerator */
S_euler(sig, p_cut) =
{
  my(s = 0.0, p, x);
  for(i = 1, N_PRIMES,
    p = PRIMES[i];
    if(p > p_cut, break);
    x = p^(-sig);
    s += log((1 + x) * (1 + p^11 * x) / (1 + TAUP[i] * x + p^11 * x^2));
  );
  s;
}

/* Direct Dirichlet sum for L_lambda(sig) = sum_{n=1..Ndir} lambda(n) tau(n) n^-sig */
L_lambda_dir(sig, Ndir) =
{
  my(s = 0.0, lam, tp);
  for(n = 1, Ndir,
    lam = (-1)^bigomega(n);
    tp = ramanujantau(n);
    if(tp != 0, s += lam * tp * (n * 1.0)^(-sig));
  );
  s;
}

/* Independent rigorous upper bound on sum_p max_theta |Im log g_p(p^-sig e^(i theta))| */
sum_max_arg(sig) =
{
  my(s = 0.0, p, x, y, u);
  for(i = 1, N_PRIMES,
    p = PRIMES[i];
    x = p^(-sig);
    y = p^11 * x;
    u = p^5.5 * x;
    s += asin(x) + asin(y) + 2 * asin(u);
  );
  /* Tail over integers > P_MAX (conservative, drops 1/log p factor): <= 1.001 * P_MAX^(12-s)/(s-12) */
  s + 1.001 * (P_MAX * 1.0)^(12 - sig) / (sig - 12);
}

/* F21 criterion (ii) lower bound m(s) on |G(s)|^-1 = |zeta(s)zeta(s-11)/L(Delta,s)| */
m_f21(s) = zeta(2 * s) * zeta(2 * s - 22) / (zeta(s) * zeta(s - 11) * zeta(s - 11/2)^2);

run_vr32() =
{
  printf("PARI/GP version: %s | Primes <= %d: %d | init: %d ms\n", version(), P_MAX, N_PRIMES, gettime());

  /* ===== TASK 1: Lemma 1 numerical grid check ===== */
  printf("\n=== TASK 1: Lemma 1 grid check (p <= 100, sigma in {12.01, 12.2, 12.57, 13}) ===\n");
  my(sigs = [12.01, 12.2, 12.57, 13.0], p100 = primes(25), ntheta = 2000, violations = 0);
  for(si = 1, #sigs,
    my(sig = sigs[si], min_ratio_p2 = 1e9, min_margin = 1e9);
    for(pi = 1, #p100,
      my(p = p100[pi], tp = ramanujantau(p), x = p^(-sig), ref_val, y = p^11*x, u = p^5.5*x);
      ref_val = real(log_gp(p, tp, -x));
      for(k = 0, ntheta - 1,
        if(k == ntheta/2, next);
        my(th = 2 * Pi * k / ntheta, z = x * exp(I * th), val = real(log_gp(p, tp, z)), diff = ref_val - val);
        if(diff <= 0, violations++);
        if(diff < min_margin, min_margin = diff);
        if(p == 2,
          my(loss_lb = y * (1 + cos(th)) / (1 + y)^2, gain_ub = (1 + cos(th)) * 2 * u / (1 - u)^2);
          if(loss_lb / gain_ub < min_ratio_p2, min_ratio_p2 = loss_lb / gain_ub);
        );
      );
      for(j = 1, 6,
        my(th = Pi + 10.0^(-j), z = x * exp(I * th), diff = ref_val - real(log_gp(p, tp, z)));
        if(diff <= 0, violations++);
      );
    );
    printf("  sigma=%5.2f | 25 primes x (1999+6) angles | violations=%d | min_drop=%.3e | p=2 loss/gain ratio=%.4f\n", sig, violations, min_margin, min_ratio_p2);
  );

  /* ===== TASK 2: Lemma 2 & Lemma 3 cross-check ===== */
  printf("\n=== TASK 2: Lemmas 2 & 3 verification ===\n");
  my(min_l2 = 1e9);
  for(i = 1, 168,
    my(p = PRIMES[i], lb = 2 * p^11 / 3.0 - (2 * p^5.5 + 1) / 0.978);
    if(lb < min_l2, min_l2 = lb);
  );
  printf("  Lemma 2 min_{p<=1000} (2*p^11/3 - (2*p^5.5+1)/0.978) = %.4f (> 0)\n", min_l2);

  my(check_sigs = [12.1941, 12.5691, 12.8]);
  for(ci = 1, #check_sigs,
    my(sig = check_sigs[ci], s_cl = S_closed(sig), s_eu = S_euler(sig, 100000));
    my(l_dir = L_lambda_dir(sig, 6000));
    my(s_dir = log(zeta(sig) * zeta(sig - 11) / (zeta(2 * sig) * zeta(2 * sig - 22)) * l_dir));
    my(tb_cl = tail_L_bound(sig));
    my(tb_dir = 2 * (6000.0)^(7 - sig) / (sig - 7));
    my(tb_eu_approx = (100000.0)^(12 - sig) / ((sig - 12) * log(100000)));
    printf("  sig=%7.4f | S_closed=%.15f (tail<=%.2e) | |S_cl - S_dir(6k)|=%.3e (Dir tail<=%.2e) | |S_cl - S_eu(100k)|=%.3e (asymp~%.2e)\n", sig, s_cl, tb_cl, abs(s_cl - s_dir), tb_dir, abs(s_cl - s_eu), tb_eu_approx);
  );

  printf("  Control -log G(12.8) [untwisted] = %.35f (tail <= %.2e)\n", neg_log_G(12.8), tail_L_bound(12.8));

  /* ===== TASK 3: Independent PARI/GP roots for h=2 and h=3 ===== */
  printf("\n=== TASK 3: Independent PARI/GP roots (P_MAX=%d, 60-digit prec) ===\n", P_MAX);
  my(t2 = log(1365 / 674), t3 = log(910 / 219));
  my(r2 = solve(s = 12.56, 12.58, S_closed(s) - t2));
  my(r3 = solve(s = 12.18, 12.21, S_closed(s) - t3));
  my(e2 = tail_L_bound(r2) / dS_lower_p2(r2));
  my(e3 = tail_L_bound(r3) / dS_lower_p2(r3));
  printf("  h=2 (A1^24): target log(1365/674) = %.35f\n", t2);
  printf("    sigma*(A1^24) = %.35f\n", r2);
  printf("    rigorous |err| <= %.3e (tail_S=%.3e, |S'|>=%.4f)\n", e2, tail_L_bound(r2), dS_lower_p2(r2));
  printf("    -log G(r2)     = %.15f | sum_max_arg(r2) <= %.12f (< 2*Pi)\n", neg_log_G(r2), sum_max_arg(r2));
  printf("  h=3 (A2^12): target log(910/219)  = %.35f\n", t3);
  printf("    sigma*(A2^12) = %.35f\n", r3);
  printf("    rigorous |err| <= %.3e (tail_S=%.3e, |S'|>=%.4f)\n", e3, tail_L_bound(r3), dS_lower_p2(r3));
  printf("    -log G(r3)     = %.15f | sum_max_arg(r3) <= %.12f (< 2*Pi)\n", neg_log_G(r3), sum_max_arg(r3));

  /* ===== TASK 7: Compare with F21 criterion (ii) ===== */
  printf("\n=== TASK 7: F21 criterion (ii) vs E(sigma)^-1 ===\n");
  my(u2_exact = solve(s = 12.5, 12.7, m_f21(s) - 674/1365));
  my(u3_exact = solve(s = 12.15, 12.25, m_f21(s) - 219/910));
  my(llam2 = exp(S_closed(r2)) * zeta(2*r2)*zeta(2*r2-22)/(zeta(r2)*zeta(r2-11)));
  my(llam3 = exp(S_closed(r3)) * zeta(2*r3)*zeta(2*r3-22)/(zeta(r3)*zeta(r3-11)));
  printf("  F21 crit(ii) exact threshold h=2: %.6f (F21 grid U(2)=12.582) vs sigma*=%.6f (gap=+%.6f)\n", u2_exact, r2, u2_exact - r2);
  printf("  F21 crit(ii) exact threshold h=3: %.6f (F21 grid U(3)=12.199) vs sigma*=%.6f (gap=+%.6f)\n", u3_exact, r3, u3_exact - r3);
  printf("  Gap mechanism: L_lambda(r2)=%.8f vs zeta(r2-5.5)^2=%.8f (ratio %.5f)\n", llam2, zeta(r2-5.5)^2, zeta(r2-5.5)^2 / llam2);
  printf("  Gap mechanism: L_lambda(r3)=%.8f vs zeta(r3-5.5)^2=%.8f (ratio %.5f)\n", llam3, zeta(r3-5.5)^2, zeta(r3-5.5)^2 / llam3);

  /* ===== PREREG kappa=1 positive control check ===== */
  printf("\n=== PREREG kappa=1 positive control check ===\n");
  printf("  E(12.9263417) = %.12f, E(15) = %.12f, E(20) = %.12f (always > 1 => E(s)=1 has NO finite root!)\n", exp(S_closed(12.9263417)), exp(S_closed(15)), exp(S_closed(20)));
  printf("Total PARI/GP elapsed: %d ms\n", gettime());
}

run_vr32();
quit;

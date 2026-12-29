#!/usr/bin/env python3
"""Independent zero finder for L(s, rho), rho = 2-dim Artin rep of the S3 field of x^3-x-1 (form eta(z)eta(23z)).
Reviewer's own code (mpmath), not sharing code with readout_c23.py.
Lambda(s) = (sqrt23/2pi)^s Gamma(s) L(s) = sum a_n [ (sqrt23/(2 pi n))^s Gamma(s, x_n) + eps (sqrt23/(2 pi n))^(1-s) Gamma(1-s, x_n) ],
x_n = 2 pi n / sqrt23.  On the line, with eps = 1 and real a_n, Lambda(1/2+iT) = 2 Re(first sum).
Usage: zeros_mp.py TMAX STEP  -> writes zeros_mp.json"""
import sys, json, time
import mpmath as mp


def qexp(N):
    # q prod (1-q^n)(1-q^{23n}) by direct power-series multiplication (not pentagonal shortcut)
    c = [0]*(N+1); c[0] = 1
    for n in range(1, N+1):
        for step in (n, 23*n):
            if step > N: continue
            for k in range(N, step-1, -1):
                c[k] -= c[k-step]
    a = [0]*(N+2)
    for k in range(N): a[k+1] = c[k]
    return a  # a[n] = coefficient of q^n

NA = 400
a = qexp(NA)

def Lam(s, nterms):
    s = mp.mpc(s)
    tot1 = mp.mpc(0); tot2 = mp.mpc(0)
    c = mp.sqrt(23)/(2*mp.pi)
    for n in range(1, nterms+1):
        if a[n] == 0: continue
        x = 2*mp.pi*n/mp.sqrt(23)
        tot1 += a[n]*(c/n)**s*mp.gammainc(s, x)
        tot2 += a[n]*(c/n)**(1-s)*mp.gammainc(1-s, x)
    return tot1, tot2

def Lam_split(s, nterms, cc):
    # Lambda via split parameter cc (independent of cc only if eps=+1 is right)
    s = mp.mpc(s); tot = mp.mpc(0); c = mp.sqrt(23)/(2*mp.pi)
    for n in range(1, nterms+1):
        if a[n] == 0: continue
        x = 2*mp.pi*n/mp.sqrt(23)
        tot += a[n]*((c/n)**s*mp.gammainc(s, x*cc) + (c/n)**(1-s)*mp.gammainc(1-s, x/cc))
    return tot

def setprec(T):
    mp.mp.dps = int(0.70*abs(T)) + 30
def nterms(T):
    return min(NA, int((0.70*abs(T) + 30)*2.303/1.31) + 10)

if __name__ == "__main__":
    TMAX = float(sys.argv[1]); STEP = float(sys.argv[2])
    out = {}
    mp.mp.dps = 40
    s = mp.mpc("0.3", "2.0")
    v1 = Lam_split(s, 80, 1); v2 = Lam_split(s, 80, mp.mpf("1.3"))
    out["eps_check_rel"] = float(abs(v1-v2)/abs(v1))
    # Dirichlet-series cross-check at s = 3: Lambda(3) vs (sqrt23/2pi)^3 Gamma(3) sum a_n n^-3 (exact a_n for n<=400)
    v = sum(t for t in Lam(3, 80))
    ds = sum(mp.mpf(a[n])/mp.mpf(n)**3 for n in range(1, NA+1))
    out["dirichlet_check_rel"] = float(abs(v - (mp.sqrt(23)/(2*mp.pi))**3*2*ds)/abs(v))
    print(out, flush=True)
    t0 = time.time()
    def Z(T):
        setprec(T)
        t1, _ = Lam(mp.mpc(0.5, T), nterms(T))
        return 2*t1.real
    zeros = []
    T = 0.05; prev = Z(T)
    while T < TMAX:
        T2 = T + STEP; cur = Z(T2)
        if mp.sign(cur) != mp.sign(prev):
            setprec(T2)
            r = mp.findroot(lambda x: Z(x), (T, T2), solver="anderson")
            zeros.append(float(r)); print("zero", float(r), round(time.time()-t0, 1), flush=True)
        T, prev = T2, cur
    out["zeros"] = zeros; out["TMAX"] = TMAX; out["STEP"] = STEP; out["seconds"] = time.time() - t0
    json.dump(out, open(sys.argv[3] if len(sys.argv) > 3 else "zeros_mp.json", "w"), indent=1)
    print(json.dumps(out))

// Pair-distance zeta of the Fibonacci chain (alpha = 1/tau) and its periodic approximants (alpha = F_{n-1}/F_n),
// with tiles S = 1, L = tau.  Z(s)/2 = sum_k [(1-{k a}) d0^-s + {k a} d1^-s], d_j = k + (floor(k a)+j)/tau.
// Tail beyond X: rho X^{1-s}/(s-1), rho = 1/(1 + a/tau); remainder <= 3 X^-sig (1 + |s|/sig)  (|E| <= 3).
// alpha = 0 gives d = k only: Z/2 = zeta(s) (negative control).
// Build: gcc -O3 -march=native -o fibz fibz.c -lm
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <complex.h>

static const double TAU = 1.6180339887498948482;
static double ALPHA; static long P = 0, Q = 1; static int RATIONAL = 0;  // alpha = P/Q when rational
static double *dd, *ww, *ll; static long nterm; static double X, RHO;

static void build(long K) {
    dd = malloc(sizeof(double) * 2 * K); ww = malloc(sizeof(double) * 2 * K); ll = malloc(sizeof(double) * 2 * K);
    RHO = 1.0 / (1.0 + ALPHA / TAU);
    X = K / RHO - 1.0;
    nterm = 0;
    for (long k = 1; k <= K; k++) {
        long fl; double fr;
        if (RATIONAL) { fl = (k * P) / Q; fr = (double)((k * P) % Q) / Q; }
        else { double v = k * ALPHA; fl = (long)floor(v); fr = v - fl; }
        for (int j = 0; j < 2; j++) {
            double w = j ? fr : 1.0 - fr; if (w <= 0) continue;
            double d = k + (fl + j) / TAU; if (d > X) continue;
            dd[nterm] = d; ww[nterm] = w; ll[nterm] = log(d); nterm++;
        }
    }
}
static double complex Zhalf(double complex s, double *err) {
    double sg = creal(s), t = cimag(s);
    double re = 0, im = 0;
    for (long i = 0; i < nterm; i++) {
        double a = ww[i] * exp(-sg * ll[i]), ph = -t * ll[i];
        re += a * cos(ph); im += a * sin(ph);
    }
    double complex tail = RHO * cpow(X, 1 - s) / (s - 1);
    if (err) *err = 3 * pow(X, -sg) * (1 + cabs(s) / sg);
    return re + I * im + tail;
}
static double dominance(void) {   // smallest sigma with w0 d0^-sig >= sum_rest w d^-sig  (series truncated: rest bound via tail)
    // first term: smallest d
    long i0 = 0; for (long i = 1; i < nterm; i++) if (dd[i] < dd[i0]) i0 = i;
    double lo = 1.0001, hi = 20;
    for (int it = 0; it < 60; it++) {
        double sg = 0.5 * (lo + hi), rest = 0;
        for (long i = 0; i < nterm; i++) if (i != i0) rest += ww[i] * pow(dd[i], -sg);
        rest += RHO * pow(X, 1 - sg) / (sg - 1) + 3 * pow(X, -sg) * (1 + sg / sg);
        if (ww[i0] * pow(dd[i0], -sg) > rest) hi = sg; else lo = sg;
    }
    printf("first term: d=%.6f w=%.6f ; sigma_dom = %.6f\n", dd[i0], ww[i0], hi);
    return hi;
}
int main(int argc, char **argv) {
    // usage: fibz <alpha-spec: tau | zero | F:n> <mode> ...
    const char *a = argv[1];
    if (!strcmp(a, "tau")) ALPHA = 1.0 / TAU;
    else if (!strcmp(a, "zero")) { ALPHA = 0; RATIONAL = 1; P = 0; Q = 1; }
    else if (!strncmp(a, "F:", 2)) {
        int n = atoi(a + 2); long f0 = 0, f1 = 1;
        for (int i = 0; i < n; i++) { long t = f0 + f1; f0 = f1; f1 = t; }   // f0 = F_n, f1 = F_{n+1}
        // alpha = F_{n-1}/F_n
        long Fn = f0, Fn1 = f1 - f0; P = Fn1; Q = Fn; RATIONAL = 1; ALPHA = (double)P / Q;
    }
    const char *mode = argv[2];
    long K = atol(argv[3]); build(K);
    if (!strcmp(mode, "dom")) { dominance(); return 0; }
    if (!strcmp(mode, "scan")) {   // scan K smin smax tmax dt ds : print local minima of |Z| (relative to neighbours)
        double smin = atof(argv[4]), smax = atof(argv[5]), tmax = atof(argv[6]), dt = atof(argv[7]), ds = atof(argv[8]);
        int ns = (int)((smax - smin) / ds) + 1, nt = (int)((tmax - 0.5) / dt) + 1;
        double *g = malloc(sizeof(double) * ns * nt);
        for (int i = 0; i < ns; i++) for (int j = 0; j < nt; j++)
            g[i * nt + j] = cabs(Zhalf(smin + i * ds + I * (0.5 + j * dt), NULL));
        for (int i = 0; i < ns; i++) for (int j = 1; j < nt - 1; j++) {
            double v = g[i * nt + j]; int ismin = 1;
            for (int di = -1; di <= 1 && ismin; di++) for (int dj = -1; dj <= 1; dj++) {
                int ii = i + di, jj = j + dj; if (ii < 0 || ii >= ns || (di == 0 && dj == 0)) continue;
                if (g[ii * nt + jj] < v) { ismin = 0; break; }
            }
            if (ismin && i > 0) printf("min %.4f %.4f %.3e\n", smin + i * ds, 0.5 + j * dt, v);
        }
        return 0;
    }
    if (!strcmp(mode, "minsig")) { // minsig K sigma tmax dt : min |Z| along the line and argmin
        double sg = atof(argv[4]), tmax = atof(argv[5]), dt = atof(argv[6]); double best = 1e9, bt = 0;
        for (double t = 0.5; t <= tmax; t += dt) { double v = cabs(Zhalf(sg + I*t, NULL)); if (v < best) { best = v; bt = t; } }
        printf("sigma=%.3f min|Z/2|=%.4e at t=%.3f\n", sg, best, bt); return 0; }
    if (!strcmp(mode, "eval")) { double e; double complex z = Zhalf(atof(argv[4]) + I*atof(argv[5]), &e);
        printf("Z/2 = %.12f %+.12fi  err<=%.2e\n", creal(z), cimag(z), e); return 0; }
    if (!strcmp(mode, "newton")) {   // newton K s t
        double complex s = atof(argv[4]) + I * atof(argv[5]);
        for (int it = 0; it < 40; it++) {
            double complex h = 1e-6, f = Zhalf(s, NULL), fp = (Zhalf(s + h, NULL) - Zhalf(s - h, NULL)) / (2 * h);
            double complex ds = f / fp; s -= ds; if (cabs(ds) < 1e-13) break;
        }
        double e; double complex f = Zhalf(s, &e);
        printf("zero %.14f %.14f |Z|=%.3e tailerr=%.3e\n", creal(s), cimag(s), cabs(f), e);
        return 0;
    }
    return 1;
}

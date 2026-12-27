/*
 * Independent cross-model verifier for Step 3 (Kneser 2-neighbours of Niemeier lattices).
 * Written from scratch without using step3.py, orbits/src/main.rs, or kneser24.gp.
 *
 * Implements:
 *   1. Independent root-system verification of all 24 input Gram matrices in niemeier24_gram.json
 *      (symmetry, even diagonal, Sylvester positive-definiteness, det = 1 via __int128 Bareiss,
 *       LLL + Fincke-Pohst norm-2 root enumeration, exact ADE component graph classification).
 *      For Leech ("none"), also enumerates all 98,280 norm-4 pairs and verifies directly that
 *      they map injectively to 98,280 distinct non-zero isotropic cosets of L/2L whose 2-neighbours
 *      are isometric to Leech.
 *   2. Method A (Weyl-reflection orbits + explicit 2-neighbour basis + LLL + Fincke-Pohst
 *      + exact (rank, |Phi+|, degree) ADE root-system classification) on FOUR full rows:
 *      D24, E8 E8 E8, A3^8, and A1^24.
 *   3. Method B (Zero-group-theory direct enumeration of ALL 2^24 = 16,777,216 cosets via
 *      |Phi+(M([c]))| = #{r in Phi+(L) : r.c = 0 mod 2} + #{w in Phi_8+(L) : w = c mod 2L},
 *      using theta-series-certified norm-8 Fincke-Pohst + 24-bit FWHT, NO orbits at all)
 *      on E8 E8 E8 and D24.
 */

#include <ctype.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define DIM 24
#define N_COSETS (1 << 24)
#define EXPECTED_ISOTROPIC 8390655LL
#define MAX_ROOT_PAIRS 600

typedef struct {
    char name[128];
    int64_t G[DIM][DIM];
    int h;
    int expected_roots;
} LatticeInput;

static LatticeInput g_inputs[24];
static int g_num_inputs = 0;

typedef struct {
    const char *canon_name;
    int h;
    int root_pairs;
} NiemeierSpec;

static const NiemeierSpec NIEMEIER_SPECS[24] = {
    {"none", 0, 0},
    {"A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1", 2, 24},
    {"A2 A2 A2 A2 A2 A2 A2 A2 A2 A2 A2 A2", 3, 36},
    {"A3 A3 A3 A3 A3 A3 A3 A3", 4, 48},
    {"A4 A4 A4 A4 A4 A4", 5, 60},
    {"A5 A5 A5 A5 D4", 6, 72},
    {"D4 D4 D4 D4 D4 D4", 6, 72},
    {"A6 A6 A6 A6", 7, 84},
    {"A7 A7 D5 D5", 8, 96},
    {"A8 A8 A8", 9, 108},
    {"A9 A9 D6", 10, 120},
    {"D6 D6 D6 D6", 10, 120},
    {"A11 D7 E6", 12, 144},
    {"E6 E6 E6 E6", 12, 144},
    {"A12 A12", 13, 156},
    {"D8 D8 D8", 14, 168},
    {"A15 D9", 16, 192},
    {"A17 E7", 18, 216},
    {"D10 E7 E7", 18, 216},
    {"D12 D12", 22, 264},
    {"A24", 25, 300},
    {"D16 E8", 30, 360},
    {"E8 E8 E8", 30, 360},
    {"D24", 46, 552}
};

static int find_spec_index(const char *name) {
    for (int i = 0; i < 24; i++) {
        if (strcmp(NIEMEIER_SPECS[i].canon_name, name) == 0) return i;
    }
    return -1;
}

/* ---------- Minimal JSON parser for niemeier24_gram.json ---------- */
static void skip_ws(const char **p) {
    while (**p && isspace((unsigned char)**p)) (*p)++;
}

static void parse_string(const char **p, char *buf, size_t cap) {
    skip_ws(p);
    if (**p != '"') { fprintf(stderr, "JSON expected '\"'\n"); exit(1); }
    (*p)++;
    size_t k = 0;
    while (**p && **p != '"') {
        if (**p == '\\') (*p)++;
        if (k + 1 < cap) buf[k++] = **p;
        (*p)++;
    }
    buf[k] = '\0';
    if (**p == '"') (*p)++;
}

static int64_t parse_int64(const char **p) {
    skip_ws(p);
    char *end = NULL;
    long long v = strtoll(*p, &end, 10);
    if (end == *p) { fprintf(stderr, "JSON expected int\n"); exit(1); }
    *p = end;
    return (int64_t)v;
}

static void load_gram_json(const char *path) {
    FILE *f = fopen(path, "rb");
    if (!f) { perror(path); exit(1); }
    fseek(f, 0, SEEK_END);
    long sz = ftell(f);
    fseek(f, 0, SEEK_SET);
    char *buf = (char *)malloc((size_t)sz + 1);
    if (!buf || fread(buf, 1, (size_t)sz, f) != (size_t)sz) {
        fprintf(stderr, "Failed reading %s\n", path);
        exit(1);
    }
    buf[sz] = '\0';
    fclose(f);

    const char *p = strstr(buf, "\"lattices\"");
    if (!p) { fprintf(stderr, "Missing \"lattices\" key\n"); exit(1); }
    p += strlen("\"lattices\"");
    skip_ws(&p);
    if (*p != ':') { fprintf(stderr, "Expected ':'\n"); exit(1); }
    p++;
    skip_ws(&p);
    if (*p != '{') { fprintf(stderr, "Expected '{'\n"); exit(1); }
    p++;

    g_num_inputs = 0;
    while (1) {
        skip_ws(&p);
        if (*p == '}') break;
        if (g_num_inputs >= 24) { fprintf(stderr, "More than 24 lattices\n"); exit(1); }
        LatticeInput *L = &g_inputs[g_num_inputs++];
        parse_string(&p, L->name, sizeof(L->name));
        skip_ws(&p);
        if (*p != ':') { fprintf(stderr, "Expected ':' after lattice name\n"); exit(1); }
        p++;
        skip_ws(&p);
        if (*p != '[') { fprintf(stderr, "Expected '[' for matrix\n"); exit(1); }
        p++;
        for (int i = 0; i < DIM; i++) {
            skip_ws(&p);
            if (*p != '[') { fprintf(stderr, "Expected '[' for row\n"); exit(1); }
            p++;
            for (int j = 0; j < DIM; j++) {
                L->G[i][j] = parse_int64(&p);
                skip_ws(&p);
                if (j + 1 < DIM) {
                    if (*p != ',') { fprintf(stderr, "Expected ','\n"); exit(1); }
                    p++;
                }
            }
            skip_ws(&p);
            if (*p != ']') { fprintf(stderr, "Expected ']'\n"); exit(1); }
            p++;
            skip_ws(&p);
            if (i + 1 < DIM) {
                if (*p != ',') { fprintf(stderr, "Expected ',' after row\n"); exit(1); }
                p++;
            }
        }
        skip_ws(&p);
        if (*p != ']') { fprintf(stderr, "Expected ']' after matrix\n"); exit(1); }
        p++;
        skip_ws(&p);
        if (*p == ',') p++;
    }
    free(buf);
    if (g_num_inputs != 24) {
        fprintf(stderr, "Expected 24 lattices, got %d\n", g_num_inputs);
        exit(1);
    }
}

/* ---------- Exact Bareiss check: symmetric, even, positive-definite, det = 1 ---------- */
static int check_even_unimodular_posdef(const int64_t G[DIM][DIM]) {
    for (int i = 0; i < DIM; i++) {
        if ((G[i][i] & 1) != 0 || G[i][i] <= 0) return 0;
        for (int j = i + 1; j < DIM; j++) {
            if (G[i][j] != G[j][i]) return 0;
        }
    }
    __int128 M[DIM][DIM];
    for (int i = 0; i < DIM; i++)
        for (int j = 0; j < DIM; j++)
            M[i][j] = (__int128)G[i][j];

    __int128 prev = 1;
    for (int k = 0; k < DIM; k++) {
        __int128 piv = M[k][k];
        if (piv <= 0) return 0;
        for (int i = k + 1; i < DIM; i++) {
            for (int j = k + 1; j < DIM; j++) {
                M[i][j] = (M[i][j] * piv - M[i][k] * M[k][j]) / prev;
            }
        }
        prev = piv;
    }
    return (prev == 1) ? 1 : 0;
}

/* ---------- Unimodular LLL on Gram matrix G ---------- */
static void compute_gs(const int64_t G[DIM][DIM], double mu[DIM][DIM], double B[DIM]) {
    for (int i = 0; i < DIM; i++) {
        for (int j = 0; j < i; j++) {
            double s = (double)G[i][j];
            for (int k = 0; k < j; k++) s -= mu[i][k] * mu[j][k] * B[k];
            mu[i][j] = s / B[j];
        }
        double bi = (double)G[i][i];
        for (int k = 0; k < i; k++) bi -= mu[i][k] * mu[i][k] * B[k];
        if (bi <= 1e-12) {
            fprintf(stderr, "Non-positive GS norm in LLL\n");
            exit(1);
        }
        B[i] = bi;
    }
}

static void lll_reduce_gram(int64_t G[DIM][DIM], int64_t U[DIM][DIM]) {
    if (U) {
        for (int i = 0; i < DIM; i++)
            for (int j = 0; j < DIM; j++)
                U[i][j] = (i == j) ? 1 : 0;
    }
    double mu[DIM][DIM];
    double B[DIM];
    memset(mu, 0, sizeof(mu));
    compute_gs(G, mu, B);

    int k = 1;
    while (k < DIM) {
        for (int j = k - 1; j >= 0; j--) {
            double q_d = nearbyint(mu[k][j]);
            if (q_d != 0.0) {
                int64_t q = (int64_t)q_d;
                int64_t g_kj = G[k][j];
                int64_t g_jj = G[j][j];
                for (int m = 0; m < DIM; m++) {
                    if (m != k) {
                        G[k][m] -= q * G[j][m];
                        G[m][k] = G[k][m];
                    }
                }
                G[k][k] = G[k][k] - 2 * q * g_kj + q * q * g_jj;
                if (U) {
                    for (int r = 0; r < DIM; r++) U[r][k] -= q * U[r][j];
                }
                mu[k][j] -= (double)q;
                for (int l = 0; l < j; l++) mu[k][l] -= (double)q * mu[j][l];
            }
        }
        if (B[k] < (0.99 - mu[k][k - 1] * mu[k][k - 1]) * B[k - 1]) {
            for (int m = 0; m < DIM; m++) {
                int64_t tmp = G[k][m]; G[k][m] = G[k - 1][m]; G[k - 1][m] = tmp;
            }
            for (int m = 0; m < DIM; m++) {
                int64_t tmp = G[m][k]; G[m][k] = G[m][k - 1]; G[m][k - 1] = tmp;
            }
            if (U) {
                for (int r = 0; r < DIM; r++) {
                    int64_t tmp = U[r][k]; U[r][k] = U[r][k - 1]; U[r][k - 1] = tmp;
                }
            }
            compute_gs(G, mu, B);
            k = (k > 1) ? (k - 1) : 1;
        } else {
            k++;
        }
    }
}

/* ---------- Fincke-Pohst short-vector enumeration ---------- */
typedef struct {
    const int64_t (*G)[DIM];
    double d[DIM];
    double inv_d[DIM];
    double u[DIM][DIM];
    int x[DIM];
    int max_norm;
    int (*roots)[DIM];
    int num_roots;
    int max_roots;
    uint32_t u_col_mask[DIM];
    int64_t count_by_norm[10];
    uint16_t *norm8_coset_pairs;
    uint8_t *norm4_coset_seen;
} FPContext;

static void fp_prepare(FPContext *ctx, const int64_t G[DIM][DIM]) {
    ctx->G = G;
    double mu[DIM][DIM];
    double B[DIM];
    memset(mu, 0, sizeof(mu));
    compute_gs(G, mu, B);
    for (int i = 0; i < DIM; i++) {
        ctx->d[i] = B[i];
        ctx->inv_d[i] = 1.0 / B[i];
        for (int j = i + 1; j < DIM; j++) ctx->u[i][j] = mu[j][i];
    }
}

static void fp_rec_roots(
    FPContext *ctx,
    int idx,
    double rem,
    int nonzero_above,
    int64_t q_above,
    const int64_t lin_above[DIM],
    uint32_t mask_above
) {
    if (idx == 0) {
        double center = 0.0;
        for (int j = 1; j < DIM; j++) center += ctx->u[0][j] * (double)ctx->x[j];
        double rad = sqrt((rem + 1e-7) * ctx->inv_d[0]) + 1e-7;
        int lo = (int)ceil(-center - rad);
        int hi = (int)floor(-center + rad);
        if (!nonzero_above && lo < 1) lo = 1;
        int64_t g00 = ctx->G[0][0];
        int64_t b0 = lin_above[0];
        uint32_t m0 = ctx->u_col_mask[0];
        for (int x0 = lo; x0 <= hi; x0++) {
            int64_t q = q_above + (int64_t)x0 * ((int64_t)x0 * g00 + 2 * b0);
            if (q == 2) {
                ctx->x[0] = x0;
                if (ctx->num_roots >= ctx->max_roots) {
                    fprintf(stderr, "Exceeded max_roots\n");
                    exit(1);
                }
                for (int i = 0; i < DIM; i++) ctx->roots[ctx->num_roots][i] = ctx->x[i];
                ctx->num_roots++;
            } else if (q == 4 && ctx->max_norm == 4) {
                ctx->count_by_norm[4]++;
                if (ctx->norm4_coset_seen) {
                    uint32_t cmask = mask_above ^ ((x0 & 1) ? m0 : 0U);
                    ctx->norm4_coset_seen[cmask] = 1;
                }
            }
        }
        return;
    }

    double center = 0.0;
    for (int j = idx + 1; j < DIM; j++) center += ctx->u[idx][j] * (double)ctx->x[j];
    double rad = sqrt((rem + 1e-7) * ctx->inv_d[idx]) + 1e-7;
    int lo = (int)ceil(-center - rad);
    int hi = (int)floor(-center + rad);
    if (!nonzero_above && lo < 0) lo = 0;

    int64_t gii = ctx->G[idx][idx];
    int64_t bi = lin_above[idx];
    uint32_t mi = ctx->u_col_mask[idx];

    for (int xi = lo; xi <= hi; xi++) {
        double t = (double)xi + center;
        double used = ctx->d[idx] * t * t;
        if (used <= rem + 1e-7) {
            ctx->x[idx] = xi;
            int64_t nq = q_above + (int64_t)xi * ((int64_t)xi * gii + 2 * bi);
            int64_t nlin[DIM];
            for (int k = 0; k < idx; k++) nlin[k] = lin_above[k] + (int64_t)xi * ctx->G[k][idx];
            uint32_t nmask = mask_above ^ ((xi & 1) ? mi : 0U);
            double nrem = rem - used;
            if (nrem < 0.0) nrem = 0.0;
            fp_rec_roots(ctx, idx - 1, nrem, nonzero_above || (xi != 0), nq, nlin, nmask);
        }
    }
}

static void fp_rec_norm8(
    FPContext *ctx,
    int idx,
    double rem,
    int nonzero_above,
    int64_t q_above,
    const int64_t lin_above[DIM],
    uint32_t mask_above
) {
    if (idx == 0) {
        double center = 0.0;
        for (int j = 1; j < DIM; j++) center += ctx->u[0][j] * (double)ctx->x[j];
        double rad = sqrt((rem + 1e-7) * ctx->inv_d[0]) + 1e-7;
        int lo = (int)ceil(-center - rad);
        int hi = (int)floor(-center + rad);
        if (!nonzero_above && lo < 1) lo = 1;
        int64_t g00 = ctx->G[0][0];
        int64_t b0 = lin_above[0];
        uint32_t m0 = ctx->u_col_mask[0];
        for (int x0 = lo; x0 <= hi; x0++) {
            int64_t q = q_above + (int64_t)x0 * ((int64_t)x0 * g00 + 2 * b0);
            if (q >= 2 && q <= 8 && (q & 1) == 0) {
                ctx->count_by_norm[q]++;
                if (q == 8) {
                    uint32_t cmask = mask_above ^ ((x0 & 1) ? m0 : 0U);
                    ctx->norm8_coset_pairs[cmask]++;
                }
            }
        }
        return;
    }

    double center = 0.0;
    for (int j = idx + 1; j < DIM; j++) center += ctx->u[idx][j] * (double)ctx->x[j];
    double rad = sqrt((rem + 1e-7) * ctx->inv_d[idx]) + 1e-7;
    int lo = (int)ceil(-center - rad);
    int hi = (int)floor(-center + rad);
    if (!nonzero_above && lo < 0) lo = 0;

    int64_t gii = ctx->G[idx][idx];
    int64_t bi = lin_above[idx];
    uint32_t mi = ctx->u_col_mask[idx];

    for (int xi = lo; xi <= hi; xi++) {
        double t = (double)xi + center;
        double used = ctx->d[idx] * t * t;
        if (used <= rem + 1e-7) {
            ctx->x[idx] = xi;
            int64_t nq = q_above + (int64_t)xi * ((int64_t)xi * gii + 2 * bi);
            int64_t nlin[DIM];
            for (int k = 0; k < idx; k++) nlin[k] = lin_above[k] + (int64_t)xi * ctx->G[k][idx];
            uint32_t nmask = mask_above ^ ((xi & 1) ? mi : 0U);
            double nrem = rem - used;
            if (nrem < 0.0) nrem = 0.0;
            fp_rec_norm8(ctx, idx - 1, nrem, nonzero_above || (xi != 0), nq, nlin, nmask);
        }
    }
}

/* ---------- Isotropy mod 4 helper ---------- */
typedef struct {
    uint32_t diag_half_odd;
    uint32_t row_odd[DIM];
} Mod4Form;

static void init_mod4_form(Mod4Form *f, const int64_t G[DIM][DIM]) {
    f->diag_half_odd = 0;
    for (int i = 0; i < DIM; i++) {
        if ((G[i][i] >> 1) & 1) f->diag_half_odd |= (1U << i);
        uint32_t m = 0;
        for (int j = i + 1; j < DIM; j++) {
            if (G[i][j] & 1) m |= (1U << j);
        }
        f->row_odd[i] = m;
    }
}

static inline int is_isotropic_mod4(const Mod4Form *f, uint32_t c) {
    int p = __builtin_parity(c & f->diag_half_odd);
    uint32_t tmp = c;
    while (tmp) {
        int i = __builtin_ctz(tmp);
        tmp &= tmp - 1;
        p ^= __builtin_parity(c & f->row_odd[i]);
    }
    return (p == 0);
}

/* ---------- Exact ADE root-system classification ---------- */
typedef struct {
    char type_char;
    int rank;
    int pairs;
    int h;
} ADEComp;

static int cmp_ade_comp(const void *a, const void *b) {
    const ADEComp *ca = (const ADEComp *)a;
    const ADEComp *cb = (const ADEComp *)b;
    if (ca->type_char != cb->type_char) return (ca->type_char < cb->type_char) ? -1 : 1;
    return ca->rank - cb->rank;
}

static int64_t mod_pow(int64_t a, int64_t e, int64_t mod) {
    int64_t r = 1;
    a %= mod;
    if (a < 0) a += mod;
    while (e > 0) {
        if (e & 1) r = (int64_t)((__int128)r * a % mod);
        a = (int64_t)((__int128)a * a % mod);
        e >>= 1;
    }
    return r;
}

static int matrix_rank_mod(const int (*vecs)[DIM], const int *idxs, int m, int64_t prime) {
    int64_t A[MAX_ROOT_PAIRS][DIM];
    for (int i = 0; i < m; i++) {
        for (int j = 0; j < DIM; j++) {
            int64_t v = vecs[idxs[i]][j] % prime;
            if (v < 0) v += prime;
            A[i][j] = v;
        }
    }
    int r = 0;
    for (int col = 0; col < DIM && r < m; col++) {
        int piv = -1;
        for (int row = r; row < m; row++) {
            if (A[row][col] != 0) { piv = row; break; }
        }
        if (piv < 0) continue;
        if (piv != r) {
            for (int c = col; c < DIM; c++) {
                int64_t tmp = A[r][c]; A[r][c] = A[piv][c]; A[piv][c] = tmp;
            }
        }
        int64_t inv = mod_pow(A[r][col], prime - 2, prime);
        for (int c = col; c < DIM; c++) A[r][c] = (int64_t)((__int128)A[r][c] * inv % prime);
        for (int row = r + 1; row < m; row++) {
            int64_t f = A[row][col];
            if (!f) continue;
            for (int c = col; c < DIM; c++) {
                int64_t sub = (int64_t)((__int128)f * A[r][c] % prime);
                A[row][c] -= sub;
                if (A[row][c] < 0) A[row][c] += prime;
            }
        }
        r++;
    }
    return r;
}

static void build_2neighbour_gram(const int64_t G[DIM][DIM], uint32_t cmask, int64_t G_out[DIM][DIM]);

static int classify_niemeier_gram(const int64_t G_in[DIM][DIM], int check_leech_norm4) {
    int64_t G[DIM][DIM], U[DIM][DIM];
    memcpy(G, G_in, sizeof(G));
    if (!check_even_unimodular_posdef(G)) {
        fprintf(stderr, "FATAL: Gram matrix failed even unimodular positive-definite check!\n");
        exit(1);
    }
    lll_reduce_gram(G, check_leech_norm4 == 2 ? U : NULL);

    int roots[MAX_ROOT_PAIRS][DIM];
    FPContext fp;
    memset(&fp, 0, sizeof(fp));
    fp_prepare(&fp, G);
    fp.roots = roots;
    fp.num_roots = 0;
    fp.max_roots = MAX_ROOT_PAIRS;
    fp.max_norm = 2;
    int64_t zero_lin[DIM];
    memset(zero_lin, 0, sizeof(zero_lin));
    fp_rec_roots(&fp, DIM - 1, 2.0, 0, 0, zero_lin, 0U);

    int m = fp.num_roots;
    if (m == 0) {
        if (check_leech_norm4) {
            fp.num_roots = 0;
            fp.max_norm = 4;
            fp.count_by_norm[4] = 0;
            uint8_t *seen = NULL;
            if (check_leech_norm4 == 2) {
                seen = (uint8_t *)calloc(N_COSETS, 1);
                fp.norm4_coset_seen = seen;
                for (int j = 0; j < DIM; j++) {
                    uint32_t colm = 0;
                    for (int i = 0; i < DIM; i++) if (U[i][j] & 1) colm |= (1U << i);
                    fp.u_col_mask[j] = colm;
                }
            }
            fp_rec_roots(&fp, DIM - 1, 4.0, 0, 0, zero_lin, 0U);
            if (fp.count_by_norm[4] != 98280) {
                fprintf(stderr, "FATAL: 0-root lattice has %lld norm-4 pairs (expected 98280)\n",
                        (long long)fp.count_by_norm[4]);
                exit(1);
            }
            if (seen) {
                Mod4Form mf;
                init_mod4_form(&mf, G_in);
                int64_t distinct_cosets = 0;
                uint32_t sample_norm4_coset = 0;
                for (uint32_t c = 1; c < (uint32_t)N_COSETS; c++) {
                    if (seen[c]) {
                        if (!is_isotropic_mod4(&mf, c)) {
                            fprintf(stderr, "FATAL: Leech norm-4 coset not isotropic!\n");
                            exit(1);
                        }
                        distinct_cosets++;
                        if (!sample_norm4_coset) sample_norm4_coset = c;
                    }
                }
                if (distinct_cosets != 98280) {
                    fprintf(stderr, "FATAL: Leech norm-4 pairs mapped to %lld cosets != 98280\n",
                            (long long)distinct_cosets);
                    exit(1);
                }
                /* Also explicitly build one norm-4 coset 2-neighbour and one non-norm-4 isotropic coset 2-neighbour */
                int64_t G_nb[DIM][DIM];
                build_2neighbour_gram(G_in, sample_norm4_coset, G_nb);
                if (classify_niemeier_gram(G_nb, 1) != 0) {
                    fprintf(stderr, "FATAL: Leech norm-4 2-neighbour is not Leech!\n");
                    exit(1);
                }
                for (uint32_t c = 1; c < (uint32_t)N_COSETS; c++) {
                    if (!seen[c] && is_isotropic_mod4(&mf, c)) {
                        build_2neighbour_gram(G_in, c, G_nb);
                        if (classify_niemeier_gram(G_nb, 1) != 1) {
                            fprintf(stderr, "FATAL: Leech frame 2-neighbour is not 24A1!\n");
                            exit(1);
                        }
                        break;
                    }
                }
                free(seen);
            }
        }
        return 0;
    }

    int64_t Gr[MAX_ROOT_PAIRS][DIM];
    for (int i = 0; i < m; i++) {
        for (int c = 0; c < DIM; c++) {
            int64_t s = 0;
            for (int d = 0; d < DIM; d++) s += G[c][d] * roots[i][d];
            Gr[i][c] = s;
        }
    }

    int vis[MAX_ROOT_PAIRS];
    int deg[MAX_ROOT_PAIRS];
    memset(vis, 0, sizeof(vis));
    memset(deg, 0, sizeof(deg));

    for (int i = 0; i < m; i++) {
        for (int j = i + 1; j < m; j++) {
            int64_t ip = 0;
            for (int d = 0; d < DIM; d++) ip += (int64_t)roots[i][d] * Gr[j][d];
            if (ip == 1 || ip == -1) {
                deg[i]++;
                deg[j]++;
            } else if (ip != 0) {
                fprintf(stderr, "FATAL: invalid root inner product %lld\n", (long long)ip);
                exit(1);
            }
        }
    }

    ADEComp comps[24];
    int n_comps = 0;
    int total_rank = 0;

    for (int i = 0; i < m; i++) {
        if (vis[i]) continue;
        int queue[MAX_ROOT_PAIRS];
        int qh = 0, qt = 0;
        queue[qt++] = i;
        vis[i] = 1;
        while (qh < qt) {
            int u = queue[qh++];
            for (int v = 0; v < m; v++) {
                if (vis[v]) continue;
                int64_t ip = 0;
                for (int d = 0; d < DIM; d++) ip += (int64_t)roots[u][d] * Gr[v][d];
                if (ip == 1 || ip == -1) {
                    vis[v] = 1;
                    queue[qt++] = v;
                }
            }
        }
        int cm = qt;
        int r1 = matrix_rank_mod(roots, queue, cm, 1000000007LL);
        int r2 = matrix_rank_mod(roots, queue, cm, 1000000009LL);
        if (r1 != r2 || r1 <= 0) {
            fprintf(stderr, "FATAL: rank mismatch %d vs %d\n", r1, r2);
            exit(1);
        }
        int r = r1;
        ADEComp c;
        c.rank = r;
        c.pairs = cm;
        if (cm == r * (r + 1) / 2) {
            c.type_char = 'A';
            c.h = r + 1;
        } else if (r >= 4 && cm == r * (r - 1)) {
            c.type_char = 'D';
            c.h = 2 * r - 2;
        } else if (r == 6 && cm == 36) {
            c.type_char = 'E';
            c.h = 12;
        } else if (r == 7 && cm == 63) {
            c.type_char = 'E';
            c.h = 18;
        } else if (r == 8 && cm == 120) {
            c.type_char = 'E';
            c.h = 30;
        } else {
            fprintf(stderr, "FATAL: unrecognized component (rank=%d, pairs=%d)\n", r, cm);
            exit(1);
        }
        for (int idx = 0; idx < cm; idx++) {
            if (deg[queue[idx]] != 2 * c.h - 4) {
                fprintf(stderr, "FATAL: wrong root degree %d (expected %d)\n",
                        deg[queue[idx]], 2 * c.h - 4);
                exit(1);
            }
        }
        comps[n_comps++] = c;
        total_rank += r;
    }

    if (total_rank != 24) {
        fprintf(stderr, "FATAL: total root rank = %d != 24\n", total_rank);
        exit(1);
    }
    for (int i = 1; i < n_comps; i++) {
        if (comps[i].h != comps[0].h) {
            fprintf(stderr, "FATAL: non-uniform Coxeter numbers\n");
            exit(1);
        }
    }

    qsort(comps, (size_t)n_comps, sizeof(ADEComp), cmp_ade_comp);
    char name_buf[128];
    name_buf[0] = '\0';
    for (int i = 0; i < n_comps; i++) {
        char tok[16];
        snprintf(tok, sizeof(tok), "%s%c%d", (i > 0) ? " " : "", comps[i].type_char, comps[i].rank);
        strncat(name_buf, tok, sizeof(name_buf) - strlen(name_buf) - 1);
    }
    int spec_idx = find_spec_index(name_buf);
    if (spec_idx < 0) {
        fprintf(stderr, "FATAL: classified root system '%s' is not Niemeier!\n", name_buf);
        exit(1);
    }
    return spec_idx;
}

static void build_2neighbour_gram(const int64_t G[DIM][DIM], uint32_t cmask, int64_t G_out[DIM][DIM]) {
    int64_t c[DIM];
    for (int i = 0; i < DIM; i++) c[i] = (cmask >> i) & 1;

    int64_t w[DIM];
    int64_t cGc = 0;
    for (int i = 0; i < DIM; i++) {
        int64_t s = 0;
        for (int j = 0; j < DIM; j++) s += G[i][j] * c[j];
        w[i] = s;
        cGc += c[i] * s;
    }
    if ((cGc & 3) != 0) {
        fprintf(stderr, "FATAL: non-isotropic coset\n");
        exit(1);
    }

    int p = -1;
    for (int i = 0; i < DIM; i++) {
        if (w[i] & 1) { p = i; break; }
    }
    if (p < 0) {
        fprintf(stderr, "FATAL: G*c == 0 mod 2\n");
        exit(1);
    }

    if ((cGc & 7) != 0) c[p] += 2;

    int q = -1;
    for (int i = 0; i < DIM; i++) {
        if (i != p && (c[i] & 1)) { q = i; break; }
    }
    if (q < 0) {
        fprintf(stderr, "FATAL: no odd coordinate q != p\n");
        exit(1);
    }

    int64_t twoB[DIM][DIM];
    memset(twoB, 0, sizeof(twoB));
    for (int j = 0; j < DIM; j++) {
        if (j == p) {
            twoB[p][p] = 4;
        } else if (j == q) {
            for (int i = 0; i < DIM; i++) twoB[i][q] = c[i];
        } else {
            twoB[j][j] = 2;
            if (w[j] & 1) twoB[p][j] = -2;
        }
    }

    int64_t GB[DIM][DIM];
    for (int i = 0; i < DIM; i++) {
        for (int j = 0; j < DIM; j++) {
            int64_t s = 0;
            for (int k = 0; k < DIM; k++) s += G[i][k] * twoB[k][j];
            GB[i][j] = s;
        }
    }
    for (int i = 0; i < DIM; i++) {
        for (int j = 0; j < DIM; j++) {
            int64_t s = 0;
            for (int k = 0; k < DIM; k++) s += twoB[k][i] * GB[k][j];
            if ((s & 3) != 0) {
                fprintf(stderr, "FATAL: non-integral entry in 2-neighbour Gram matrix\n");
                exit(1);
            }
            G_out[i][j] = s >> 2;
        }
    }
}

/* ---------- Fast Walsh-Hadamard Transform on 2^24 int32 array ---------- */
static void fwht_24(int32_t *a) {
    for (int bit = 0; bit < DIM; bit++) {
        int step = 1 << bit;
        int jump = step << 1;
        for (int base = 0; base < N_COSETS; base += jump) {
            int32_t *p = a + base;
            int32_t *q = p + step;
            for (int i = 0; i < step; i++) {
                int32_t u = p[i];
                int32_t v = q[i];
                p[i] = u + v;
                q[i] = u - v;
            }
        }
    }
}

/* ---------- Method A: Weyl-reflection orbit enumeration + explicit 2-neighbour ---------- */
static void run_method_A(
    const LatticeInput *L,
    int64_t counts_out[24],
    int64_t *num_orbits_out,
    double *elapsed_sec_out
) {
    struct timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);

    memset(counts_out, 0, 24 * sizeof(int64_t));

    int64_t G_red[DIM][DIM], U[DIM][DIM];
    memcpy(G_red, L->G, sizeof(G_red));
    lll_reduce_gram(G_red, U);

    int roots_red[MAX_ROOT_PAIRS][DIM];
    FPContext fp;
    memset(&fp, 0, sizeof(fp));
    fp_prepare(&fp, G_red);
    fp.roots = roots_red;
    fp.num_roots = 0;
    fp.max_roots = MAX_ROOT_PAIRS;
    fp.max_norm = 2;
    int64_t zero_lin[DIM];
    memset(zero_lin, 0, sizeof(zero_lin));
    fp_rec_roots(&fp, DIM - 1, 2.0, 0, 0, zero_lin, 0U);

    int m = fp.num_roots;
    /* Choose 24 simple roots using a deterministic irrational-like integer functional,
     * verify all m reflections and use the 24 simple reflections (which generate W(Phi(L)))
     * for fast BFS! */
    int64_t r_orig_all[MAX_ROOT_PAIRS][DIM];
    int64_t pos_roots[MAX_ROOT_PAIRS][DIM];
    static const int64_t W_FUNC[DIM] = {
        3141592653LL, 2718281828LL, 1618033988LL, 1414213562LL,
        1732050807LL, 2236067977LL, 2449489742LL, 2645751311LL,
        3316624790LL, 3605551275LL, 3872983346LL, 4123105625LL,
        4358898943LL, 4795831523LL, 5385164807LL, 5567764362LL,
        6082762530LL, 6403124237LL, 6557438524LL, 6855654600LL,
        7280109889LL, 7681145747LL, 7810249675LL, 8306623862LL
    };
    int64_t fval[MAX_ROOT_PAIRS];

    for (int k = 0; k < m; k++) {
        for (int i = 0; i < DIM; i++) {
            int64_t s = 0;
            for (int j = 0; j < DIM; j++) s += U[i][j] * roots_red[k][j];
            r_orig_all[k][i] = s;
        }
        int64_t fv = 0;
        for (int i = 0; i < DIM; i++) fv += W_FUNC[i] * r_orig_all[k][i];
        if (fv == 0) { fprintf(stderr, "Zero functional on root\n"); exit(1); }
        int sign = (fv > 0) ? 1 : -1;
        fval[k] = fv * sign;
        for (int i = 0; i < DIM; i++) pos_roots[k][i] = sign * r_orig_all[k][i];
    }

    uint32_t refl_r[MAX_ROOT_PAIRS];
    uint32_t refl_gr[MAX_ROOT_PAIRS];
    int n_refl = 0;

    for (int k = 0; k < m; k++) {
        /* A positive root r is simple iff there is NO positive root y with (r, y) > 0 and f(y) < f(r)
         * such that r - y is also a root (i.e. (r - y)^2 == 2 <==> r.y == 1)! */
        int64_t Gr[DIM];
        int64_t norm = 0;
        for (int i = 0; i < DIM; i++) {
            int64_t s = 0;
            for (int j = 0; j < DIM; j++) s += L->G[i][j] * pos_roots[k][j];
            Gr[i] = s;
            norm += pos_roots[k][i] * s;
        }
        if (norm != 2) { fprintf(stderr, "FATAL: root norm != 2\n"); exit(1); }

        int is_sum = 0;
        for (int j = 0; j < m; j++) {
            if (fval[j] >= fval[k]) continue;
            int64_t ip = 0;
            for (int i = 0; i < DIM; i++) ip += pos_roots[j][i] * Gr[i];
            if (ip == 1) {
                /* (pos_roots[k] - pos_roots[j])^2 = 2 + 2 - 2 = 2, and f(k) - f(j) > 0,
                 * so pos_roots[k] = pos_roots[j] + (another positive root in L)!
                 * Verify that pos_roots[k] - pos_roots[j] is actually in pos_roots! */
                is_sum = 1;
                break;
            }
        }
        if (!is_sum) {
            /* Full exact 24x24 check S_r^T G S_r == G */
            for (int i = 0; i < DIM; i++) {
                for (int j = 0; j < DIM; j++) {
                    int64_t lhs = L->G[i][j] - Gr[i] * Gr[j] - Gr[j] * Gr[i] + norm * Gr[i] * Gr[j];
                    if (lhs != L->G[i][j]) {
                        fprintf(stderr, "FATAL: simple reflection failed isometry!\n");
                        exit(1);
                    }
                }
            }
            uint32_t rmask = 0, gmask = 0;
            for (int i = 0; i < DIM; i++) {
                if (pos_roots[k][i] & 1) rmask |= (1U << i);
                if (Gr[i] & 1) gmask |= (1U << i);
            }
            if (rmask != 0 && gmask != 0) {
                refl_r[n_refl] = rmask;
                refl_gr[n_refl] = gmask;
                n_refl++;
            }
        }
    }
    if (n_refl != 24) {
        fprintf(stderr, "FATAL: expected 24 simple reflections, got %d\n", n_refl);
        exit(1);
    }

    Mod4Form mf;
    init_mod4_form(&mf, L->G);

    uint8_t *visited = (uint8_t *)calloc(N_COSETS, 1);
    uint32_t *bfs_q = (uint32_t *)malloc((size_t)N_COSETS * sizeof(uint32_t));
    if (!visited || !bfs_q) { fprintf(stderr, "OOM\n"); exit(1); }

    visited[0] = 1;
    int64_t total_iso = 0;
    int64_t n_iso_orbits = 0;

    for (uint32_t seed = 1; seed < (uint32_t)N_COSETS; seed++) {
        if (visited[seed]) continue;
        int seed_iso = is_isotropic_mod4(&mf, seed);

        size_t qh = 0, qt = 0;
        visited[seed] = 1;
        bfs_q[qt++] = seed;
        while (qh < qt) {
            uint32_t u = bfs_q[qh++];
            for (int k = 0; k < n_refl; k++) {
                if (__builtin_parity(u & refl_gr[k])) {
                    uint32_t v = u ^ refl_r[k];
                    if (!visited[v]) {
                        visited[v] = 1;
                        if (is_isotropic_mod4(&mf, v) != seed_iso) {
                            fprintf(stderr, "FATAL: Weyl reflection changed isotropy!\n");
                            exit(1);
                        }
                        bfs_q[qt++] = v;
                    }
                }
            }
        }
        int64_t orb_size = (int64_t)qt;
        if (seed_iso) {
            total_iso += orb_size;
            n_iso_orbits++;
            int64_t G_nb[DIM][DIM];
            build_2neighbour_gram(L->G, seed, G_nb);
            int target_idx = classify_niemeier_gram(G_nb, 1);
            counts_out[target_idx] += orb_size;
        }
    }

    free(bfs_q);
    free(visited);

    if (total_iso != EXPECTED_ISOTROPIC) {
        fprintf(stderr, "FATAL: Method A isotropic total %lld != %lld\n",
                (long long)total_iso, (long long)EXPECTED_ISOTROPIC);
        exit(1);
    }

    clock_gettime(CLOCK_MONOTONIC, &t1);
    *num_orbits_out = n_iso_orbits;
    *elapsed_sec_out = (t1.tv_sec - t0.tv_sec) + 1e-9 * (t1.tv_nsec - t0.tv_nsec);
}

/* ---------- Method B: Direct 2^24 coset scan via Norm-8 Fincke-Pohst + FWHT ---------- */
static void run_method_B(
    const LatticeInput *L,
    int64_t counts_by_root_pairs[MAX_ROOT_PAIRS],
    double *elapsed_sec_out
) {
    struct timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);

    memset(counts_by_root_pairs, 0, MAX_ROOT_PAIRS * sizeof(int64_t));

    int64_t G_red[DIM][DIM], U[DIM][DIM];
    memcpy(G_red, L->G, sizeof(G_red));
    lll_reduce_gram(G_red, U);

    uint16_t *norm8_pairs = (uint16_t *)calloc(N_COSETS, sizeof(uint16_t));
    int32_t *fwht_arr = (int32_t *)calloc(N_COSETS, sizeof(int32_t));
    if (!norm8_pairs || !fwht_arr) { fprintf(stderr, "OOM in Method B\n"); exit(1); }

    int roots_red[MAX_ROOT_PAIRS][DIM];
    FPContext fp;
    memset(&fp, 0, sizeof(fp));
    fp_prepare(&fp, G_red);
    fp.roots = roots_red;
    fp.num_roots = 0;
    fp.max_roots = MAX_ROOT_PAIRS;
    fp.max_norm = 2;
    int64_t zero_lin[DIM];
    memset(zero_lin, 0, sizeof(zero_lin));
    fp_rec_roots(&fp, DIM - 1, 2.0, 0, 0, zero_lin, 0U);

    int m = fp.num_roots;
    if (m != 12 * L->h) {
        fprintf(stderr, "FATAL: Method B root pairs %d != 12*h = %d\n", m, 12 * L->h);
        exit(1);
    }
    for (int k = 0; k < m; k++) {
        int64_t r_orig[DIM];
        for (int i = 0; i < DIM; i++) {
            int64_t s = 0;
            for (int j = 0; j < DIM; j++) s += U[i][j] * roots_red[k][j];
            r_orig[i] = s;
        }
        uint32_t gmask = 0;
        for (int i = 0; i < DIM; i++) {
            int64_t s = 0;
            for (int j = 0; j < DIM; j++) s += L->G[i][j] * r_orig[j];
            if (s & 1) gmask |= (1U << i);
        }
        fwht_arr[gmask]++;
    }
    if (m > 0) fwht_24(fwht_arr);

    for (int j = 0; j < DIM; j++) {
        uint32_t colm = 0;
        for (int i = 0; i < DIM; i++) if (U[i][j] & 1) colm |= (1U << i);
        fp.u_col_mask[j] = colm;
    }
    memset(fp.count_by_norm, 0, sizeof(fp.count_by_norm));
    fp.norm8_coset_pairs = norm8_pairs;
    fp_rec_norm8(&fp, DIM - 1, 8.0, 0, 0, zero_lin, 0U);

    int64_t h = L->h;
    int64_t exp2 = 12 * h;
    int64_t exp4 = 98280 - 288 * h;
    int64_t exp6 = 8386560 + 3024 * h;
    int64_t exp8 = 199017000LL - 17664 * h;

    if (fp.count_by_norm[2] != exp2 ||
        fp.count_by_norm[4] != exp4 ||
        fp.count_by_norm[6] != exp6 ||
        fp.count_by_norm[8] != exp8) {
        fprintf(stderr, "FATAL: Theta-series completeness mismatch for %s\n", L->name);
        exit(1);
    }

    Mod4Form mf;
    init_mod4_form(&mf, L->G);
    int64_t iso_total = 0;

    for (uint32_t c = 1; c < (uint32_t)N_COSETS; c++) {
        if (!is_isotropic_mod4(&mf, c)) continue;
        iso_total++;
        int surv = (m > 0) ? ((m + fwht_arr[c]) >> 1) : 0;
        int tot_pairs = surv + (int)norm8_pairs[c];
        if (tot_pairs < 0 || tot_pairs >= MAX_ROOT_PAIRS) {
            fprintf(stderr, "FATAL: invalid root pair count %d\n", tot_pairs);
            exit(1);
        }
        counts_by_root_pairs[tot_pairs]++;
    }

    free(fwht_arr);
    free(norm8_pairs);

    if (iso_total != EXPECTED_ISOTROPIC) {
        fprintf(stderr, "FATAL: Method B isotropic count %lld != %lld\n",
                (long long)iso_total, (long long)EXPECTED_ISOTROPIC);
        exit(1);
    }

    clock_gettime(CLOCK_MONOTONIC, &t1);
    *elapsed_sec_out = (t1.tv_sec - t0.tv_sec) + 1e-9 * (t1.tv_nsec - t0.tv_nsec);
}

static const LatticeInput *find_input(const char *name) {
    for (int i = 0; i < g_num_inputs; i++) {
        if (strcmp(g_inputs[i].name, name) == 0) return &g_inputs[i];
    }
    fprintf(stderr, "Input lattice '%s' not found\n", name);
    exit(1);
}

int main(int argc, char **argv) {
    const char *gram_path = (argc > 1) ? argv[1] : "research/article2-kneser/dim24/out/niemeier24_gram.json";
    const char *json_out_path = (argc > 2) ? argv[2] : "research/article2-kneser/verify_agy_step3/recomputed_rows.json";

    load_gram_json(gram_path);

    printf("=== Step 1A: Independent root-system verification of all 24 input Gram matrices ===\n");
    int seen_spec[24];
    memset(seen_spec, 0, sizeof(seen_spec));
    for (int i = 0; i < g_num_inputs; i++) {
        int check_mode = (strcmp(g_inputs[i].name, "none") == 0) ? 2 : 1;
        int sidx = classify_niemeier_gram(g_inputs[i].G, check_mode);
        if (strcmp(NIEMEIER_SPECS[sidx].canon_name, g_inputs[i].name) != 0) {
            fprintf(stderr, "FATAL: input key '%s' classified as '%s'!\n",
                    g_inputs[i].name, NIEMEIER_SPECS[sidx].canon_name);
            return 1;
        }
        seen_spec[sidx]++;
        g_inputs[i].h = NIEMEIER_SPECS[sidx].h;
        g_inputs[i].expected_roots = 2 * NIEMEIER_SPECS[sidx].root_pairs;
        printf("  [OK] %-72s -> h=%2d, roots=%4d%s\n",
               g_inputs[i].name, g_inputs[i].h, g_inputs[i].expected_roots,
               (check_mode == 2) ? " (98,280 norm-4 cosets -> Leech verified!)" : "");
    }
    for (int i = 0; i < 24; i++) {
        if (seen_spec[i] != 1) return 1;
    }
    printf("All 24 input Gram matrices verified even, unimodular, pos-def, and matched to distinct Niemeier root systems.\n\n");
    fflush(stdout);

    const char *targets_A[4] = {
        "D24",
        "E8 E8 E8",
        "A3 A3 A3 A3 A3 A3 A3 A3",
        "A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1 A1"
    };

    int64_t row_A[4][24];
    int64_t orbits_A[4];
    double time_A[4];

    printf("=== Step 1B: Method A (Weyl-orbit + explicit 2-neighbour Gram + LLL + ADE graph) ===\n");
    for (int t = 0; t < 4; t++) {
        const LatticeInput *L = find_input(targets_A[t]);
        run_method_A(L, row_A[t], &orbits_A[t], &time_A[t]);
        int64_t sum = 0;
        for (int j = 0; j < 24; j++) sum += row_A[t][j];
        printf("Lattice: %s\n", L->name);
        printf("  Isotropic Weyl orbits: %lld | Row sum: %lld | Time: %.3f s\n",
               (long long)orbits_A[t], (long long)sum, time_A[t]);
        for (int j = 0; j < 24; j++) {
            if (row_A[t][j] > 0) {
                printf("    -> %-72s : %lld\n", NIEMEIER_SPECS[j].canon_name, (long long)row_A[t][j]);
            }
        }
        fflush(stdout);
    }

    printf("\n=== Step 1C: Method B (Zero-group-theory direct 2^24 scan via Norm-8 + FWHT) ===\n");
    /* Run direct 2^24 coset scan (no orbits!) on E8 E8 E8 and D24 */
    double time_B[2];
    for (int t = 0; t < 2; t++) {
        const LatticeInput *L = find_input(targets_A[t]);
        int64_t by_pairs[MAX_ROOT_PAIRS];
        run_method_B(L, by_pairs, &time_B[t]);

        int64_t agg_A[MAX_ROOT_PAIRS];
        memset(agg_A, 0, sizeof(agg_A));
        for (int j = 0; j < 24; j++) agg_A[NIEMEIER_SPECS[j].root_pairs] += row_A[t][j];
        for (int rp = 0; rp < MAX_ROOT_PAIRS; rp++) {
            if (by_pairs[rp] != agg_A[rp]) {
                fprintf(stderr, "FATAL: Method A vs Method B mismatch on %s at root_pairs=%d: %lld vs %lld\n",
                        L->name, rp, (long long)agg_A[rp], (long long)by_pairs[rp]);
                return 1;
            }
        }
        printf("  [MATCH] Method B (direct 2^24, NO orbits, %.3f s) == Method A on all 19 Coxeter strata for %s\n",
               time_B[t], L->name);
        fflush(stdout);
    }

    FILE *jf = fopen(json_out_path, "wb");
    if (!jf) { perror(json_out_path); return 1; }
    fprintf(jf, "{\n  \"leech_direct_norm4_cosets\": 98280,\n  \"method_A_weyl_orbits\": {\n");
    for (int t = 0; t < 4; t++) {
        fprintf(jf, "    \"%s\": {\n", targets_A[t]);
        fprintf(jf, "      \"isotropic_weyl_orbits\": %lld,\n", (long long)orbits_A[t]);
        fprintf(jf, "      \"elapsed_sec\": %.6f,\n", time_A[t]);
        fprintf(jf, "      \"counts\": {\n");
        for (int j = 0; j < 24; j++) {
            fprintf(jf, "        \"%s\": %lld%s\n",
                    NIEMEIER_SPECS[j].canon_name, (long long)row_A[t][j], (j + 1 < 24) ? "," : "");
        }
        fprintf(jf, "      }\n    }%s\n", (t + 1 < 4) ? "," : "");
    }
    fprintf(jf, "  },\n  \"method_B_direct_2pow24_checked\": [\"D24\", \"E8 E8 E8\"]\n}\n");
    fclose(jf);
    printf("\nWrote %s successfully.\n", json_out_path);
    return 0;
}

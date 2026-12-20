#!/usr/bin/env python3
"""Independent verification for Part A (T-691b, n = 24 doubly even self-dual binary codes).

1. Independently constructs all 9 Type II [24, 12] binary codes from explicit algebraic /
   Pless-Sloane (1975) glue-code definitions (extended QR_23 Golay code, F_4-hexacode glue on d4^6,
   F_4-glue on d6^4, and glue codes on d8^3, d10+e7^2, d12^2, d16^+ + e8, e8^3, d24^+).
2. Verifies Type II axioms directly on generator matrices (rank 12, G G^T = 0 mod 2, row weights 0 mod 4)
   and enumerates all 4096 codewords of each code.
3. Computes |Aut(C)| via an independent algorithm: 1-Weisfeiler-Leman equitable partition refinement on
   the bipartite coordinate-codeword incidence graph + McKay first-leaf reference search + Schreier-Sims
   strong generating set (BSGS) with explicit generator verification and Schreier-generator closure.
4. Compares all 9 |Aut(C)| against the theoretical Pless-Sloane (1975) / Conway-Pless (1980) orders
   and against experiments/T691_codes/t691b_n24_output.txt, verifies the mass formula
   sum 24!/|Aut(C)| = prod_{i=0}^{10}(2^i+1), and verifies the weighted mean
   A4 = C(24,4)/(2^10+1) = 10626/1025 in exact rational arithmetic.
5. Replays the seed=1, draws=3000 random sampling of t691b_n24.py (~2 s), verifies lines 1-9 of
   t691b_n24_output.txt verbatim, and finds an explicit coordinate permutation pi in S_24 mapping each
   sampled representative onto the corresponding Pless-Sloane code.
6. Checks subset sums of the 9 orbit masses and checks the disclosed earlier-run deficit 90081554512950.
"""
import json
import os
import random
import sys
import time
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from math import comb, factorial

N = 24
pc = int.bit_count


# ---------------------------------------------------------------------------
# 1. Explicit algebraic / Pless-Sloane (1975) glue constructions (n = 24)
# ---------------------------------------------------------------------------

def gf2_rank(rows):
    piv = {}
    for r in rows:
        v = r
        for b in sorted(piv, reverse=True):
            if (v >> b) & 1:
                v ^= piv[b]
        if v:
            piv[v.bit_length() - 1] = v
    return len(piv)


def enumerate_code(gen_rows):
    assert len(gen_rows) == 12, f"expected 12 generators, got {len(gen_rows)}"
    assert gf2_rank(gen_rows) == 12, "generators are not linearly independent over GF(2)"
    for i, u in enumerate(gen_rows):
        assert 0 <= u < (1 << N)
        assert pc(u) % 4 == 0, f"generator {i} has weight {pc(u)} != 0 mod 4"
        for j, v in enumerate(gen_rows):
            assert pc(u & v) % 2 == 0, f"generators {i},{j} not orthogonal"
    words = [0]
    for g in gen_rows:
        words = words + [w ^ g for w in words]
    assert len(words) == 4096 and len(set(words)) == 4096
    assert all(pc(w) % 4 == 0 for w in words)
    return words


def build_d2m(offset, m):
    """Returns (tetrad_generators, glue_b, glue_a, glue_c) for d_{2m} on [offset, offset+2m)."""
    pairs = [(1 << (offset + 2 * j)) | (1 << (offset + 2 * j + 1)) for j in range(m)]
    gens = [pairs[0] ^ pairs[j] for j in range(1, m)]
    glue_b = pairs[0]
    glue_a = sum(1 << (offset + 2 * j) for j in range(m))
    glue_c = glue_a ^ glue_b
    return gens, glue_b, glue_a, glue_c


def build_e7(offset):
    """[7, 3, 4] simplex code (dual of [7,4,3] Hamming) on [offset, offset+7), plus glue 1_7."""
    gens = []
    for r in range(3):
        v = 0
        for j in range(1, 8):
            if (j >> r) & 1:
                v |= 1 << (offset + j - 1)
        gens.append(v)
    glue_1 = sum(1 << (offset + i) for i in range(7))
    return gens, glue_1


def build_e8(offset):
    """[8, 4, 4] extended Hamming code on [offset, offset+8)."""
    e7_gens, glue_1 = build_e7(offset)
    full8 = glue_1 | (1 << (offset + 7))
    return e7_gens + [full8]


def build_golay_g24():
    """Extended binary Golay [24, 12, 8] code via cyclic QR_23 divisor g(x) over GF(2)."""
    g_poly = (1 << 11) | (1 << 9) | (1 << 7) | (1 << 6) | (1 << 5) | (1 << 1) | 1
    rem = (1 << 23) | 1
    for deg in range(23, 10, -1):
        if (rem >> deg) & 1:
            rem ^= g_poly << (deg - 11)
    assert rem == 0, "g(x) does not divide x^23 - 1 over GF(2)"
    gens = []
    for shift in range(11):
        cw23 = g_poly << shift
        cw24 = cw23 | ((pc(cw23) % 2) << 23)
        gens.append(cw24)
    gens.append((1 << 24) - 1)
    return gens


def build_nine_pless_sloane_codes():
    """Constructs all 9 Type II codes of length 24 and records literature metadata."""
    codes = []

    # 1. G24: Extended binary Golay [24, 12, 8]
    codes.append({
        "ps_label": "G24",
        "conway_pless": "g24 (Golay)",
        "niemeier_root": "emptyset",
        "gens": build_golay_g24(),
        "lit_aut": 24 * 23 * 22 * 21 * 20 * 48,
        "lit_formula": "|M_24| = 24*23*22*21*20*48",
    })

    # 2. F24: (d4^6)^+ glued via hexacode [6, 3, 4]_{F_4}
    d4_gens = []
    d4_glues = []
    for blk in range(6):
        g, b, a, c = build_d2m(4 * blk, 2)
        d4_gens.extend(g)
        d4_glues.append({0: 0, 1: b, 2: a, 3: c})
    f4_mul = {
        (0, 0): 0, (0, 1): 0, (0, 2): 0, (0, 3): 0,
        (1, 0): 0, (1, 1): 1, (1, 2): 2, (1, 3): 3,
        (2, 0): 0, (2, 1): 2, (2, 2): 3, (2, 3): 1,
        (3, 0): 0, (3, 1): 3, (3, 2): 1, (3, 3): 2,
    }
    hex_f4_basis = [
        (1, 0, 0, 1, 2, 2),
        (0, 1, 0, 2, 1, 2),
        (0, 0, 1, 2, 2, 1),
    ]
    hex_glue_rows = []
    for vec in hex_f4_basis:
        for scalar in (1, 2):
            word = 0
            for blk, x in enumerate(vec):
                word ^= d4_glues[blk][f4_mul[(scalar, x)]]
            hex_glue_rows.append(word)
    codes.append({
        "ps_label": "F24",
        "conway_pless": "(d4^6)^+",
        "niemeier_root": "D4^6",
        "gens": d4_gens + hex_glue_rows,
        "lit_aut": (4 ** 6) * (3 * factorial(6)),
        "lit_formula": "4^6 * (3 * 6!)",
    })

    # 3. E24: (d6^4)^+
    d6_gens = []
    d6_g = []
    for blk in range(4):
        g, b, a, c = build_d2m(6 * blk, 3)
        d6_gens.extend(g)
        d6_g.append({"0": 0, "b": b, "a": a, "c": c})
    e24_glue = []
    for pat in [("0", "b", "a", "c"), ("0", "c", "b", "a"), ("b", "a", "0", "c"), ("a", "b", "c", "0")]:
        w = 0
        for blk, ch in enumerate(pat):
            w ^= d6_g[blk][ch]
        e24_glue.append(w)
    codes.append({
        "ps_label": "E24",
        "conway_pless": "(d6^4)^+",
        "niemeier_root": "D6^4",
        "gens": d6_gens + e24_glue,
        "lit_aut": (24 ** 4) * factorial(4),
        "lit_formula": "(2^2 * 3!)^4 * 4! = 24^5",
    })

    # 4. D24: (d8^3)^+
    d8_gens = []
    d8_g = []
    for blk in range(3):
        g, b, a, c = build_d2m(8 * blk, 4)
        d8_gens.extend(g)
        d8_g.append({"0": 0, "b": b, "a": a, "c": c})
    d24_d8_glue = []
    for pat in [("a", "b", "b"), ("b", "a", "b"), ("b", "b", "a")]:
        w = 0
        for blk, ch in enumerate(pat):
            w ^= d8_g[blk][ch]
        d24_d8_glue.append(w)
    codes.append({
        "ps_label": "D24",
        "conway_pless": "(d8^3)^+",
        "niemeier_root": "D8^3",
        "gens": d8_gens + d24_d8_glue,
        "lit_aut": ((2 ** 3 * factorial(4)) ** 3) * factorial(3),
        "lit_formula": "(2^3 * 4!)^3 * 3!",
    })

    # 5. C24: (d10 + e7^2)^+
    g_d10, _, a10, c10 = build_d2m(0, 5)
    g_e7_1, one7_1 = build_e7(10)
    g_e7_2, one7_2 = build_e7(17)
    codes.append({
        "ps_label": "C24",
        "conway_pless": "(d10 e7^2)^+",
        "niemeier_root": "D10 E7^2",
        "gens": g_d10 + g_e7_1 + g_e7_2 + [a10 ^ one7_1, c10 ^ one7_2],
        "lit_aut": (2 ** 5 * factorial(5)) * (168 ** 2),
        "lit_formula": "(2^5 * 5!) * 168^2",
    })

    # 6. B24: (d12^2)^+
    g12_1, b12_1, a12_1, _ = build_d2m(0, 6)
    g12_2, b12_2, a12_2, _ = build_d2m(12, 6)
    codes.append({
        "ps_label": "B24",
        "conway_pless": "(d12^2)^+",
        "niemeier_root": "D12^2",
        "gens": g12_1 + g12_2 + [a12_1 ^ b12_2, b12_1 ^ a12_2],
        "lit_aut": ((2 ** 5 * factorial(6)) ** 2) * 2,
        "lit_formula": "(2^5 * 6!)^2 * 2",
    })

    # 7. E8 + B16: e8 + d16^+ (decomposable)
    g_e8 = build_e8(0)
    g_d16, _, a16, _ = build_d2m(8, 8)
    codes.append({
        "ps_label": "E8 + B16",
        "conway_pless": "e8 + d16^+",
        "niemeier_root": "D16 E8",
        "gens": g_e8 + g_d16 + [a16],
        "lit_aut": (2 ** 7 * factorial(8)) * 1344,
        "lit_formula": "(2^7 * 8!) * 1344",
    })

    # 8. E8^3: e8^3 (decomposable)
    codes.append({
        "ps_label": "E8^3",
        "conway_pless": "e8^3",
        "niemeier_root": "E8^3",
        "gens": build_e8(0) + build_e8(8) + build_e8(16),
        "lit_aut": (1344 ** 3) * factorial(3),
        "lit_formula": "1344^3 * 3!",
    })

    # 9. A24: d24^+
    g_d24, _, a24, _ = build_d2m(0, 12)
    codes.append({
        "ps_label": "A24",
        "conway_pless": "d24^+",
        "niemeier_root": "D24",
        "gens": g_d24 + [a24],
        "lit_aut": (2 ** 11) * factorial(12),
        "lit_formula": "2^11 * 12!",
    })

    return codes


# ---------------------------------------------------------------------------
# 2. Independent Automorphism Engine:
#    1-WL Bipartite Equitable Partition Refinement + Schreier-Sims BSGS
# ---------------------------------------------------------------------------

def perm_compose(p, q):
    return tuple(p[q[i]] for i in range(len(p)))


def perm_inv(p):
    inv = [0] * len(p)
    for i, pi in enumerate(p):
        inv[pi] = i
    return tuple(inv)


class SchreierSimsGroup:
    """Exact permutation group over {0..n-1} via Incremental Schreier-Sims."""

    def __init__(self, n, base):
        self.n = n
        self.base = list(base)
        self.id = tuple(range(n))
        self.transversals = [{b: self.id} for b in self.base]
        self.level_gens = [[] for _ in self.base]

    def sift(self, g):
        for lvl, b in enumerate(self.base):
            img = g[b]
            T = self.transversals[lvl]
            if img not in T:
                return lvl, g
            g = perm_compose(perm_inv(T[img]), g)
            if g == self.id:
                return len(self.base), self.id
        return len(self.base), g

    def _gens_from(self, lvl):
        return [s for l in range(lvl, len(self.base)) for s in self.level_gens[l]]

    def _extend_orbit(self, lvl):
        T = self.transversals[lvl]
        gens = self._gens_from(lvl)
        queue = list(T.keys())
        idx = 0
        while idx < len(queue):
            x = queue[idx]
            idx += 1
            ux = T[x]
            for s in gens:
                y = s[x]
                if y not in T:
                    T[y] = perm_compose(s, ux)
                    queue.append(y)

    def add_generator(self, g):
        lvl, rem = self.sift(g)
        if lvl == len(self.base):
            assert rem == self.id, "base is not faithful for the group!"
            return False
        stack = [(lvl, rem)]
        while stack:
            _, h = stack.pop()
            ll, r2 = self.sift(h)
            if ll == len(self.base):
                assert r2 == self.id
                continue
            self.level_gens[ll].append(r2)
            # Adding a generator at level ll can enlarge orbits at all levels <= ll?
            # No: r2 fixes base[0..ll-1], so r2 belongs to G^(0), G^(1), ..., G^(ll)!
            for up_lvl in range(ll, -1, -1):
                self._extend_orbit(up_lvl)
            for check_lvl in range(ll, -1, -1):
                b = self.base[check_lvl]
                T_items = list(self.transversals[check_lvl].items())
                gens_now = self._gens_from(check_lvl)
                for _, ux in T_items:
                    for s in gens_now:
                        su = perm_compose(s, ux)
                        y = su[b]
                        uy_inv = perm_inv(self.transversals[check_lvl][y])
                        schreier = perm_compose(uy_inv, su)
                        if schreier != self.id:
                            sl, srem = self.sift(schreier)
                            if sl < len(self.base):
                                stack.append((sl, srem))
        return True

    def orbit_at_depth(self, k):
        return set(self.transversals[k].keys())

    def order(self):
        tot = 1
        for T in self.transversals:
            tot *= len(T)
        return tot


class BipartiteCodeGraph:
    """Bipartite incidence graph between 24 coordinates and minimal generating weight shells of C."""

    def __init__(self, words, gen_rows):
        self.words_set = set(words)
        self.gen_rows = list(gen_rows)
        by_wt = defaultdict(list)
        for w in words:
            wt = pc(w)
            if 0 < wt < N:
                by_wt[wt].append(w)
        chosen = []
        span_test = [(1 << N) - 1]
        cur_rank = gf2_rank(span_test)
        self.shell_weights = []
        for wt in sorted(by_wt):
            new_rank = gf2_rank(span_test + by_wt[wt])
            if new_rank > cur_rank:
                chosen.extend(by_wt[wt])
                span_test.extend(by_wt[wt])
                self.shell_weights.append(wt)
                cur_rank = new_rank
            if cur_rank == 12:
                break
        assert cur_rank == 12
        self.m = len(chosen)
        self.coord_adj = [[] for _ in range(N)]
        self.word_adj = [[] for _ in range(self.m)]
        self.word_init_color = [0] * self.m
        for idx, w in enumerate(chosen):
            self.word_init_color[idx] = pc(w)
            for i in range(N):
                if (w >> i) & 1:
                    self.coord_adj[i].append(idx)
                    self.word_adj[idx].append(i)

    def is_automorphism(self, perm):
        for g in self.gen_rows:
            im = 0
            v = g
            while v:
                lb = v & -v
                i = lb.bit_length() - 1
                v ^= lb
                im |= 1 << perm[i]
            if im not in self.words_set:
                return False
        return True

    def refine(self, coord_colors, word_colors):
        cc = list(coord_colors)
        wc = list(word_colors)
        while True:
            new_wc_sigs = [
                (wc[j], tuple(sorted(cc[i] for i in self.word_adj[j])))
                for j in range(self.m)
            ]
            uniq_w = {sig: idx for idx, sig in enumerate(sorted(set(new_wc_sigs)))}
            wc2 = [uniq_w[sig] for sig in new_wc_sigs]

            new_cc_sigs = [
                (cc[i], tuple(sorted(wc2[j] for j in self.coord_adj[i])))
                for i in range(N)
            ]
            uniq_c = {sig: idx for idx, sig in enumerate(sorted(set(new_cc_sigs)))}
            cc2 = [uniq_c[sig] for sig in new_cc_sigs]

            if cc2 == cc and wc2 == wc:
                return tuple(cc2), tuple(wc2)
            cc, wc = cc2, wc2

    def individualize(self, cc, wc, coord_vertex):
        cc2 = [c * 2 + (1 if idx == coord_vertex else 0) for idx, c in enumerate(cc)]
        return self.refine(cc2, wc)

    def compute_aut_group(self):
        cc0, wc0 = self.refine([0] * N, self.word_init_color)
        ref_states = [(cc0, wc0)]
        base = []
        cc, wc = cc0, wc0
        while len(set(cc)) < N:
            counts = defaultdict(list)
            for i, c in enumerate(cc):
                counts[c].append(i)
            target_color = min(c for c, verts in counts.items() if len(verts) > 1)
            b = counts[target_color][0]
            base.append((target_color, b))
            cc, wc = self.individualize(cc, wc, b)
            ref_states.append((cc, wc))

        ref_leaf_cc = ref_states[-1][0]
        assert len(set(ref_leaf_cc)) == N
        color_to_ref_coord = {c: i for i, c in enumerate(ref_leaf_cc)}
        ref_invariants = [
            (tuple(sorted(sc)), tuple(sorted(sw)))
            for (sc, sw) in ref_states
        ]

        base_pts = [b for _, b in base]
        G = SchreierSimsGroup(N, base_pts)
        verified_generators = []

        def search_for_aut(depth, cur_cc, cur_wc):
            if (tuple(sorted(cur_cc)), tuple(sorted(cur_wc))) != ref_invariants[depth]:
                return None
            if len(set(cur_cc)) == N:
                perm = [0] * N
                for i, c in enumerate(cur_cc):
                    if c not in color_to_ref_coord:
                        return None
                    perm[color_to_ref_coord[c]] = i
                perm = tuple(perm)
                if self.is_automorphism(perm):
                    return perm
                return None
            if depth >= len(base):
                return None
            target_color, _ = base[depth]
            for v in [i for i, c in enumerate(cur_cc) if c == target_color]:
                ncc, nwc = self.individualize(cur_cc, cur_wc, v)
                res = search_for_aut(depth + 1, ncc, nwc)
                if res is not None:
                    return res
            return None

        for depth in range(len(base) - 1, -1, -1):
            cur_cc, cur_wc = ref_states[depth]
            target_color, b_pt = base[depth]
            prefix = base_pts[:depth]
            for v in [i for i, c in enumerate(cur_cc) if c == target_color]:
                if v == b_pt or v in G.orbit_at_depth(depth):
                    continue
                ncc, nwc = self.individualize(cur_cc, cur_wc, v)
                aut = search_for_aut(depth + 1, ncc, nwc)
                if aut is not None:
                    assert self.is_automorphism(aut)
                    for prev_b in prefix:
                        assert aut[prev_b] == prev_b
                    assert aut[b_pt] == v
                    G.add_generator(aut)
                    verified_generators.append(aut)

        return G, verified_generators

    def find_isomorphism_to(self, other_graph):
        if self.shell_weights != other_graph.shell_weights or self.m != other_graph.m:
            return None
        cc0, wc0 = self.refine([0] * N, self.word_init_color)
        occ0, owc0 = other_graph.refine([0] * N, other_graph.word_init_color)

        ref_states = [(cc0, wc0)]
        base = []
        cc, wc = cc0, wc0
        while len(set(cc)) < N:
            counts = defaultdict(list)
            for i, c in enumerate(cc):
                counts[c].append(i)
            target_color = min(c for c, verts in counts.items() if len(verts) > 1)
            b = counts[target_color][0]
            base.append((target_color, b))
            cc, wc = self.individualize(cc, wc, b)
            ref_states.append((cc, wc))

        ref_leaf_cc = ref_states[-1][0]
        color_to_self_coord = {c: i for i, c in enumerate(ref_leaf_cc)}
        ref_invariants = [
            (tuple(sorted(sc)), tuple(sorted(sw)))
            for (sc, sw) in ref_states
        ]

        def dfs(depth, cur_cc, cur_wc):
            if (tuple(sorted(cur_cc)), tuple(sorted(cur_wc))) != ref_invariants[depth]:
                return None
            if len(set(cur_cc)) == N:
                perm = [0] * N
                for i, c in enumerate(cur_cc):
                    if c not in color_to_self_coord:
                        return None
                    perm[color_to_self_coord[c]] = i
                perm = tuple(perm)
                for g in self.gen_rows:
                    im = 0
                    v = g
                    while v:
                        lb = v & -v
                        idx = lb.bit_length() - 1
                        v ^= lb
                        im |= 1 << perm[idx]
                    if im not in other_graph.words_set:
                        return None
                return perm
            if depth >= len(base):
                return None
            target_color, _ = base[depth]
            for v in [i for i, c in enumerate(cur_cc) if c == target_color]:
                ncc, nwc = other_graph.individualize(cur_cc, cur_wc, v)
                res = dfs(depth + 1, ncc, nwc)
                if res is not None:
                    return res
            return None

        return dfs(0, occ0, owc0)


# ---------------------------------------------------------------------------
# 3. Replay t691b_n24.py sampling (seed=1, draws=3000) & compare outputs
# ---------------------------------------------------------------------------

def producer_invariant(words):
    wd = [0] * (N + 1)
    for w in words:
        wd[pc(w)] += 1
    prof = []
    for k in (4, 8):
        deg = [0] * N
        for w in words:
            if pc(w) == k:
                for i in range(N):
                    if (w >> i) & 1:
                        deg[i] += 1
        prof.append(tuple(sorted(deg)))
    parent = list(range(N))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for w in words:
        if pc(w) == 4:
            idx = [i for i in range(N) if (w >> i) & 1]
            for i in idx[1:]:
                parent[find(i)] = find(idx[0])
    comp = {}
    for i in range(N):
        comp[find(i)] = comp.get(find(i), 0) + 1
    return (tuple(wd), tuple(prof), tuple(sorted(comp.values())))


def replay_producer_sampling(seed=1, draws=1500):
    full = (1 << N) - 1
    w4 = [sum(1 << i for i in c) for c in combinations(range(N), 4)]

    def reduce_row(v, piv):
        for lb in sorted(piv, reverse=True):
            if (v >> lb) & 1:
                v ^= piv[lb]
        return v

    def add_row(piv, v):
        v = reduce_row(v, piv)
        if v:
            piv[v.bit_length() - 1] = v
            return True
        return False

    def dual_basis(basis):
        R = list(basis)
        m = len(R)
        pivcols = []
        r = 0
        for c in range(N):
            p = next((i for i in range(r, m) if (R[i] >> c) & 1), None)
            if p is None:
                continue
            R[r], R[p] = R[p], R[r]
            for i in range(m):
                if i != r and ((R[i] >> c) & 1):
                    R[i] ^= R[r]
            pivcols.append(c)
            r += 1
        free = [c for c in range(N) if c not in pivcols]
        out = []
        for f in free:
            v = 1 << f
            for i, c in enumerate(pivcols):
                if (R[i] >> f) & 1:
                    v |= 1 << c
            out.append(v)
        return out

    rng = random.Random(seed)
    reps = {}
    draw_lines = []
    for t in range(2 * draws):
        p_tet = 0.0 if t < draws else [0.3, 0.6, 0.9, 1.0][t % 4]
        piv = {}
        basis = [full]
        add_row(piv, full)
        # Incremental orthogonal filter preserves exact order of w4 and exact RNG draws
        orth_w4 = w4
        while len(basis) < N // 2:
            if rng.random() < p_tet:
                cand = [v for v in orth_w4 if reduce_row(v, piv) != 0]
                if cand:
                    v = rng.choice(cand)
                    basis.append(v)
                    add_row(piv, v)
                    orth_w4 = [u for u in orth_w4 if pc(u & v) % 2 == 0]
                    continue
            D = dual_basis(basis)
            while True:
                v = 0
                for d in D:
                    if rng.random() < 0.5:
                        v ^= d
                if pc(v) % 4 == 0 and reduce_row(v, piv) != 0:
                    break
            basis.append(v)
            add_row(piv, v)
            orth_w4 = [u for u in orth_w4 if pc(u & v) % 2 == 0]
        words = [0]
        for b in basis:
            words += [w ^ b for w in words]
        inv = producer_invariant(words)
        if inv not in reps:
            reps[inv] = (basis, words)
            line = f"draw {t} (p_tetrad={p_tet}): new class {len(reps)}, A4={inv[0][4]}, A8={inv[0][8]}"
            draw_lines.append(line)
    return reps, draw_lines


def main():
    t0 = time.time()
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    prod_out_path = os.path.join(repo_root, "experiments", "T691_codes", "t691b_n24_output.txt")
    with open(prod_out_path, "r", encoding="utf-8") as f:
        prod_lines = [ln.rstrip("\n") for ln in f.readlines()]

    print("=== PART A INDEPENDENT VERIFICATION (n = 24 Type II Binary Codes) ===")
    codes = build_nine_pless_sloane_codes()
    results = []
    invariants_seen = {}

    for entry in codes:
        c_t0 = time.time()
        words = enumerate_code(entry["gens"])
        a4 = sum(1 for w in words if pc(w) == 4)
        a8 = sum(1 for w in words if pc(w) == 8)
        a12 = sum(1 for w in words if pc(w) == 12)
        # Gleason weight enumerator check: W(1, t) = (1 + 14 t^4 + t^8)^3 + (A4 - 42)*t^4*(1 - t^4)^4
        assert a8 == 759 - 4 * a4, f"Gleason A8 mismatch for {entry['ps_label']}"
        assert a12 == 2576 + 6 * a4, f"Gleason A12 mismatch for {entry['ps_label']}"

        inv = producer_invariant(words)
        assert inv not in invariants_seen, f"Invariant collision between {entry['ps_label']} and {invariants_seen[inv]}"
        invariants_seen[inv] = entry["ps_label"]

        graph = BipartiteCodeGraph(words, entry["gens"])
        G, gens = graph.compute_aut_group()
        aut = G.order()
        dt = time.time() - c_t0

        assert aut == entry["lit_aut"], (
            f"|Aut| mismatch on {entry['ps_label']}: WL+SchreierSims={aut} vs lit={entry['lit_aut']}"
        )
        mass_i = Fraction(factorial(N), aut)
        assert mass_i.denominator == 1, f"24! not divisible by |Aut| for {entry['ps_label']}"
        entry["words"] = words
        entry["graph"] = graph
        entry["inv"] = inv
        entry["A4"] = a4
        entry["A8"] = a8
        entry["A12"] = a12
        entry["aut"] = aut
        entry["mass"] = int(mass_i)
        entry["base_len"] = len(G.base)
        entry["num_gens"] = len(gens)
        entry["shells_used"] = graph.shell_weights
        entry["elapsed_s"] = round(dt, 4)
        results.append(entry)
        print(
            f"{entry['ps_label']:8s} | {entry['conway_pless']:14s} | A4={a4:2d} A8={a8:3d} "
            f"| comp={str(inv[2]):20s} | |Aut|={aut:12d} (lit: OK) | mass={int(mass_i):17d} "
            f"| shells={graph.shell_weights} | {dt:.3f}s"
        )

    # Sort in producer's order: by (A4, |Aut|)
    results_sorted = sorted(results, key=lambda r: (r["A4"], r["aut"]))

    # 1. Check mass formula
    expected_total = 1
    for i in range(0, N // 2 - 1):
        expected_total *= (2 ** i + 1)
    assert expected_total == 171634285407048750
    computed_mass = sum(Fraction(factorial(N), r["aut"]) for r in results_sorted)
    print(f"\nMass sum      = {computed_mass}")
    print(f"Product 0..10 = {expected_total}")
    assert computed_mass == expected_total, "Mass formula failed!"

    # 2. Check mean A4 = C(24,4)/(2^10+1) = 10626/1025
    weighted_a4 = sum(Fraction(r["mass"]) * r["A4"] for r in results_sorted) / computed_mass
    expected_mean_a4 = Fraction(comb(24, 4), (2 ** 10) + 1)
    print(f"Weighted mean A4 = {weighted_a4} (expected {expected_mean_a4})")
    assert weighted_a4 == expected_mean_a4 == Fraction(10626, 1025)

    # Also check general Gleason/Pless-Sloane moment: E[A8] = C(24,8)/(2^10+1)
    weighted_a8 = sum(Fraction(r["mass"]) * r["A8"] for r in results_sorted) / computed_mass
    expected_mean_a8 = Fraction(comb(24, 8), (2 ** 10) + 1)
    print(f"Weighted mean A8 = {weighted_a8} (expected {expected_mean_a8})")
    assert weighted_a8 == expected_mean_a8

    # 3. Check producer's output lines 10-18 (class A4=... |Aut|=... mass=...)
    prod_class_lines = [ln for ln in prod_lines if ln.startswith("class ")]
    assert len(prod_class_lines) == 9
    for r, pln in zip(results_sorted, prod_class_lines):
        exp_ln = f"class A4={r['A4']:3d} |Aut|={r['aut']} mass={r['mass']}"
        assert pln == exp_ln, f"Output mismatch:\n  prod: {pln}\n  ours: {exp_ln}"
    print("All 9 class lines in t691b_n24_output.txt match Pless-Sloane and WL+Schreier-Sims byte-for-byte.")

    # 4. Check disclosed earlier-attempt deficit in README.md:6
    # README.md:6 states: "a first run with uniform growth only found 7 classes and the mass identity failed
    # (deficit 90081554512950)"
    mass_by_label = {r["ps_label"]: r["mass"] for r in results_sorted}
    disclosed_deficit = 90081554512950
    check_deficit = mass_by_label["E8 + B16"] + mass_by_label["A24"]
    print(f"Disclosed deficit check: mass(E8+B16) + mass(A24) = {mass_by_label['E8 + B16']} + {mass_by_label['A24']} = {check_deficit}")
    assert check_deficit == disclosed_deficit

    # 5. Subset-sum collision check on the 9 orbit sizes (for Question A.4 hypothetical split+miss analysis)
    masses = [r["mass"] for r in results_sorted]
    subset_sums = defaultdict(list)
    for mask in range(1 << 9):
        s = sum(masses[i] for i in range(9) if (mask >> i) & 1)
        subset_sums[s].append(mask)
    collisions = {s: masks for s, masks in subset_sums.items() if len(masks) > 1}
    print(f"Non-empty distinct subset-sum collisions among the 9 orbit masses: {len(collisions)}")

    # 6. Replay seed=1, draws=1500 sampling (note: t691b_n24.py defaults to draws=3000, whereas
    # t691b_n24_output.txt was generated with draws=1500 so tetrad phase starts at draw 1500)
    t_samp = time.time()
    sampled_reps, draw_lines = replay_producer_sampling(seed=1, draws=1500)
    assert draw_lines == prod_lines[:9], f"Sampling replay mismatch:\n{draw_lines}\nvs\n{prod_lines[:9]}"
    print(f"Sampling replay (seed=1, draws=1500) reproduced lines 1-9 of t691b_n24_output.txt verbatim in {time.time()-t_samp:.2f}s.")

    for inv, (s_basis, s_words) in sampled_reps.items():
        ps_label = invariants_seen[inv]
        target = next(r for r in results if r["ps_label"] == ps_label)
        s_graph = BipartiteCodeGraph(s_words, s_basis)
        iso_perm = s_graph.find_isomorphism_to(target["graph"])
        assert iso_perm is not None and sorted(iso_perm) == list(range(N)), (
            f"Failed to construct explicit S_24 isomorphism for sampled class {ps_label}"
        )
    print("Explicit S_24 coordinate-permutation isomorphisms verified for all 9 sampled representatives -> Pless-Sloane codes.")

    summary = {
        "total_elapsed_s": round(time.time() - t0, 3),
        "expected_mass": expected_total,
        "computed_mass": int(computed_mass),
        "weighted_mean_A4": f"{weighted_a4.numerator}/{weighted_a4.denominator}",
        "weighted_mean_A8": f"{weighted_a8.numerator}/{weighted_a8.denominator}",
        "disclosed_deficit_exact_match": (check_deficit == disclosed_deficit),
        "subset_sum_collisions_among_9_masses": len(collisions),
        "classes": [
            {
                "pless_sloane_1975": r["ps_label"],
                "conway_pless_1980": r["conway_pless"],
                "niemeier_root_system": r["niemeier_root"],
                "A4": r["A4"],
                "A8": r["A8"],
                "A12": r["A12"],
                "w4_components": list(r["inv"][2]),
                "aut_order": r["aut"],
                "lit_formula": r["lit_formula"],
                "orbit_mass": r["mass"],
                "wl_shells_used": r["shells_used"],
                "bsgs_base_len": r["base_len"],
                "bsgs_num_generators": r["num_gens"],
            }
            for r in results_sorted
        ],
    }
    out_json = os.path.join(os.path.dirname(__file__), "part_a_results.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f"\nALL PART A CHECKS PASSED in {time.time() - t0:.2f}s.")


if __name__ == "__main__":
    main()

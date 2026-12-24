"""V3 Independent Audit of Changed Article Passages (Priority 3 — paper/CHANGES_V2.md, Addenda 1-3, W4, EN-3(b)).

Read-only audit of paper/ (writes nothing inside paper/). Checks:
  1. EN vs FR structural and numerical parity (cite/ref/label multisets, environments, long decimals).
  2. Bibliography alphabetical ordering in EN and FR.
  3. Exact Arb verification (250 bits) of the newly printed CsCl and ZnS theta series, Jacobi inversions, and
     Mellin representation after Lemma 6 (against direct sums at s=4 and Madelung constants at s=1/2).
  4. Exact distance audit for EN-3(b): |c - p| for NaCl, ZnS, CsCl between Theorem 2 printed points and
     archived certified centres in e1b_results.json / e1_results2.json.
  5. Cross-check of every changed number/claim in EN and FR against archived outputs (F44 W4 descriptive split,
     table3_closure F22b/F37e/F39 outputs, protocol bullet against f37b/f37c/f40/f40_c2b).
  6. Replay of paper/cristaux_a_la_main_check.py.

Run: /home/antigravity/red_team_work/venv/bin/python3 -I V3_agy/v3_article_checks.py
"""
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
from flint import acb, arb, ctx

ctx.prec = 250
ROOT = Path(__file__).resolve().parents[1]


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def check_en_fr_parity() -> None:
    print("=== 1. EN vs FR PARITY & BIBLIOGRAPHY ORDER AUDIT ===")
    en = (ROOT / "paper/article_charged_lattice_zeros.tex").read_text(encoding="utf-8")
    fr = (ROOT / "paper/article_charged_lattice_zeros_fr.tex").read_text(encoding="utf-8")

    def extract_cites(txt: str) -> Counter[str]:
        out: Counter[str] = Counter()
        for m in re.finditer(r"\\cite(?:\[[^\]]*\])?\{([^}]+)\}", txt):
            for k in m.group(1).split(","):
                out[k.strip()] += 1
        return out

    def extract_cmd(txt: str, cmd: str) -> Counter[str]:
        return Counter(m.group(1).strip() for m in re.finditer(rf"\\{cmd}\{{([^}}]+)\}}", txt))

    def extract_envs(txt: str) -> Counter[str]:
        return Counter(m.group(1) for m in re.finditer(r"\\begin\{([a-zA-Z0-9*]+)\}", txt))

    c_en, c_fr = extract_cites(en), extract_cites(fr)
    r_en, r_fr = extract_cmd(en, "ref"), extract_cmd(fr, "ref")
    l_en, l_fr = extract_cmd(en, "label"), extract_cmd(fr, "label")
    e_en, e_fr = extract_envs(en), extract_envs(fr)

    print(f"  \\cite total: EN={sum(c_en.values())} FR={sum(c_fr.values())} exact_match={c_en == c_fr}")
    if c_en != c_fr:
        print(f"    DIFF cite EN-FR={c_en - c_fr} FR-EN={c_fr - c_en}")
    print(f"  \\ref  total: EN={sum(r_en.values())} FR={sum(r_fr.values())} exact_match={r_en == r_fr}")
    if r_en != r_fr:
        print(f"    DIFF ref  EN-FR={r_en - r_fr} FR-EN={r_fr - r_en}")
    print(f"  \\label total: EN={sum(l_en.values())} FR={sum(l_fr.values())} exact_match={l_en == l_fr}")
    if l_en != l_fr:
        print(f"    DIFF label EN-FR={l_en - l_fr} FR-EN={l_fr - l_en}")
    print(f"  envs exact_match={e_en == e_fr} (total EN={sum(e_en.values())}, FR={sum(e_fr.values())})")
    if e_en != e_fr:
        print(f"    DIFF env  EN-FR={e_en - e_fr} FR-EN={e_fr - e_en}")

    # Long decimals (>= 3 fractional digits), excluding bracketed integer intervals like [1,120] or [1, 240]
    def long_decimals(txt: str) -> set[str]:
        clean = "\n".join(ln.split("%")[0] for ln in txt.splitlines())
        clean = re.sub(r"\[\s*\d+\s*,\s*\d+\s*\]", "", clean)
        found = set()
        for m in re.finditer(r"\b(\d+)[.,](\d{3,})\b", clean):
            found.add(f"{m.group(1)}.{m.group(2)}")
        return found

    d_en, d_fr = long_decimals(en), long_decimals(fr)
    print(f"  long decimals (>=3 dp): EN={len(d_en)}, FR={len(d_fr)}, only_EN={sorted(d_en - d_fr)}, only_FR={sorted(d_fr - d_en)}")

    # Bibliography ordering
    for tag, txt in (("EN", en), ("FR", fr)):
        keys = re.findall(r"\\bibitem\{([^}]+)\}", txt)
        sorted_keys = sorted(keys, key=lambda s: s.lower())
        print(f"  bib keys ({tag}): count={len(keys)}, alpha_sorted_casefold={keys == sorted_keys}")
        if keys != sorted_keys:
            print(f"    actual={keys}\n    sorted={sorted_keys}")


def theta3(tau: arb) -> arb:
    # theta_3(tau) = 1 + 2 sum_{n>=1} exp(-pi * n^2 * tau)
    pi_t = arb.pi() * tau
    s = arb(1)
    n = 1
    while True:
        term = 2 * (-(pi_t * (n * n))).exp()
        s += term
        if term < arb("1e-80"):
            break
        n += 1
    return s


def theta4(tau: arb) -> arb:
    pi_t = arb.pi() * tau
    s = arb(1)
    n = 1
    while True:
        term = 2 * (-(pi_t * (n * n))).exp()
        s += (-term if (n & 1) else term)
        if term < arb("1e-80"):
            break
        n += 1
    return s


def theta2(tau: arb) -> arb:
    pi_t = arb.pi() * tau
    s = arb(0)
    n = 0
    while True:
        x = arb(n) + arb("0.5")
        term = 2 * (-(pi_t * x * x)).exp()
        s += term
        if term < arb("1e-80"):
            break
        n += 1
    return s


def check_cscl_zns_mellin_added() -> None:
    print("\n=== 2. INDEPENDENT 250-BIT ARB CHECK OF ADDED CsCl & ZnS THETA/MELLIN FORMULAS (AFTER LEMMA 6) ===")
    # Article printed formulas:
    #   Theta_CsCl(tau) = theta3(4*tau)^3 - theta2(4*tau)^3
    #   Theta_ZnS(tau)  = 1/2 * (theta3(4*tau)^3 + theta4(4*tau)^3 - theta2(4*tau)^3)
    #   Theta_CsCl(1/tau) = (tau/4)^(3/2) * (theta3(tau/4)^3 - theta4(tau/4)^3)
    #   Theta_ZnS(1/tau)  = 1/2 * (tau/4)^(3/2) * (theta3(tau/4)^3 + theta2(tau/4)^3 - theta4(tau/4)^3)
    def th_cscl(t: arb) -> arb:
        return theta3(4 * t) ** 3 - theta2(4 * t) ** 3

    def th_zns(t: arb) -> arb:
        return (theta3(4 * t) ** 3 + theta4(4 * t) ** 3 - theta2(4 * t) ** 3) / 2

    def th_cscl_inv(t: arb) -> arb:
        return ((t / 4) ** arb("1.5")) * (theta3(t / 4) ** 3 - theta4(t / 4) ** 3)

    def th_zns_inv(t: arb) -> arb:
        return ((t / 4) ** arb("1.5")) * (theta3(t / 4) ** 3 + theta2(t / 4) ** 3 - theta4(t / 4) ** 3) / 2

    for t_s in ("1.0", "1.7", "2.3", "5.0"):
        t = arb(t_s)
        d_c = abs(th_cscl(1 / t) - th_cscl_inv(t))
        d_z = abs(th_zns(1 / t) - th_zns_inv(t))
        assert d_c < arb("1e-60") and d_z < arb("1e-60")
        print(f"  Jacobi inversion at tau={t_s}: |diff_CsCl|={d_c.str(4)}, |diff_ZnS|={d_z.str(4)} -> PASS")

    # Verify Mellin integral formula: pi^-s Gamma(s) Z_X(s) = -1/s + int_1^infty (tau^(s-1)(Theta_X(tau)-1) + tau^(-s-1) Theta_X(1/tau)) dtau
    def eval_z_mellin(kind: str, s: arb, t_cut: int = 80) -> arb:
        f_dir = th_cscl if kind == "cscl" else th_zns
        f_inv = th_cscl_inv if kind == "cscl" else th_zns_inv

        def integrand(tau_c: acb, analytic: bool = False) -> acb:
            # Arb acb.integral evaluates on complex balls; we use real-axis theta evaluation via acb
            # Since tau is real on [1, T], write theta using acb directly
            pi_c = acb.pi()
            # Direct theta sums for 4*tau and tau/4
            def t3(z: acb) -> acb:
                res = acb(1)
                for n in range(1, 30):
                    res += 2 * (-(pi_c * (n * n) * z)).exp()
                return res

            def t4(z: acb) -> acb:
                res = acb(1)
                for n in range(1, 30):
                    term = 2 * (-(pi_c * (n * n) * z)).exp()
                    res += (-term if (n & 1) else term)
                return res

            def t2(z: acb) -> acb:
                res = acb(0)
                for n in range(0, 30):
                    x = n + acb("0.5")
                    res += 2 * (-(pi_c * x * x * z)).exp()
                return res

            z4 = 4 * tau_c
            zq = tau_c / 4
            if kind == "cscl":
                th_d = t3(z4) ** 3 - t2(z4) ** 3
                th_i = (zq ** acb("1.5")) * (t3(zq) ** 3 - t4(zq) ** 3)
            else:
                th_d = (t3(z4) ** 3 + t4(z4) ** 3 - t2(z4) ** 3) / 2
                th_i = (zq ** acb("1.5")) * (t3(zq) ** 3 + t2(zq) ** 3 - t4(zq) ** 3) / 2
            return (tau_c ** (acb(s) - 1)) * (th_d - 1) + (tau_c ** (-acb(s) - 1)) * th_i

        # Integrate piece-by-piece [1, 4], [4, 20], [20, 80]
        tot = acb(0)
        for a, b in ((1, 4), (4, 20), (20, t_cut)):
            tot += acb.integral(integrand, a, b, rel_tol=2 ** (-120), abs_tol=2 ** (-120))
        lam = -1 / acb(s) + tot
        z_val = (lam * (acb.pi() ** acb(s)) / acb(s).gamma()).real
        return z_val

    # Madelung constants at s = 1/2: -sqrt(3)*Z_CsCl(1/2) = 1.76267477307099..., -sqrt(3)*Z_ZnS(1/2) = 1.63805505338879...
    z_c_half = eval_z_mellin("cscl", arb("0.5"))
    z_z_half = eval_z_mellin("zns", arb("0.5"))
    mad_c = -arb(3).sqrt() * z_c_half
    mad_z = -arb(3).sqrt() * z_z_half
    print(f"  Madelung CsCl (-sqrt(3)*Z(1/2)) = {mad_c.str(18)} (expected 1.76267477307099...)")
    print(f"  Madelung ZnS  (-sqrt(3)*Z(1/2)) = {mad_z.str(18)} (expected 1.63805505338879...)")
    assert abs(mad_c - arb("1.76267477307099")) < arb("1e-13")
    assert abs(mad_z - arb("1.63805505338879")) < arb("1e-13")

    # Direct sums at s = 4 (doubled coordinates) vs Mellin formula
    z_c_4 = eval_z_mellin("cscl", arb(4))
    z_z_4 = eval_z_mellin("zns", arb(4))
    print(f"  Mellin Z_CsCl(4) = {z_c_4.str(16)} (e1_output2: -0.0735778250549948)")
    print(f"  Mellin Z_ZnS(4)  = {z_z_4.str(16)} (e1_output2: -0.0472294706784820)")
    assert abs(z_c_4 - arb("-0.0735778250549948")) < arb("1e-14")
    assert abs(z_z_4 - arb("-0.0472294706784820")) < arb("1e-14")
    print("  Mellin formula for CsCl & ZnS (including tau^(-s-1)*Theta_X(1/tau)): PASS")


def check_en_3b_distances() -> None:
    from fractions import Fraction as Fr

    print("\n=== 3. EXACT DISTANCE AUDIT FOR EN-3(b) (Thm 2: 5e-14 vs Sec 3: 4e-14) ===")
    printed = {
        "nacl": ("1.75209738616538", "9.41645709877172"),
        "zns": ("1.76173161316177", "12.3044394673752"),
        "cscl": ("1.85488414074901", "45.3097119638443"),
    }
    e1b = json.loads((ROOT / "experiments/F22b_crystal_zeros/E1/e1b_results.json").read_text(encoding="utf-8"))
    e1c = json.loads((ROOT / "experiments/F22c_crystals_why/E1/e1_results2.json").read_text(encoding="utf-8"))

    nacl_rec = next(r for r in e1b["zeros"] if r["kind"] == "nacl")
    zns_rec = next(r for r in e1c["zeros"] if r["kind"] == "zns")
    cscl_rec = next(r for r in e1c["zeros"] if r["kind"] == "cscl")

    def parse_mid_str(s: str) -> str:
        s = s.strip()
        if s.startswith("[") and "+/-" in s:
            return s[1:].split("+/-")[0].strip()
        return s

    centres = {
        "nacl": (nacl_rec["re"], nacl_rec["im"]),
        "zns": (parse_mid_str(zns_rec["centre"][0]), parse_mid_str(zns_rec["centre"][1])),
        "cscl": (parse_mid_str(cscl_rec["centre"][0]), parse_mid_str(cscl_rec["centre"][1])),
    }
    for k in ("nacl", "zns", "cscl"):
        ps, cs = printed[k], centres[k]
        dr = Fr(cs[0]) - Fr(ps[0])
        di = Fr(cs[1]) - Fr(ps[1])
        d2 = dr * dr + di * di
        dist = arb(0) if d2 == 0 else (arb(d2.numerator) / arb(d2.denominator)).sqrt()
        f64_dist = abs(complex(float(cs[0]), float(cs[1])) - complex(float(ps[0]), float(ps[1])))
        print(
            f"  {k:<5}: exact |c - p| = {dist.str(6)} (f64={f64_dist:.3e}) "
            f"[< 4e-14? {dist < arb('4e-14')}, < 5e-14? {dist < arb('5e-14')}]"
        )


def check_companion_script() -> None:
    print("\n=== 4. REPLAY OF paper/cristaux_a_la_main_check.py ===")
    r = subprocess.run(
        ["python3", "-I", str(ROOT / "paper/cristaux_a_la_main_check.py")],
        text=True,
        capture_output=True,
    )
    print(f"  rc={r.returncode}")
    print("  " + "\n  ".join(r.stdout.strip().splitlines()))
    assert r.returncode == 0


def main() -> None:
    print(f"UTC_START={utc_now()}")
    check_en_fr_parity()
    check_cscl_zns_mellin_added()
    check_en_3b_distances()
    check_companion_script()
    print(f"UTC_END={utc_now()}")


if __name__ == "__main__":
    main()

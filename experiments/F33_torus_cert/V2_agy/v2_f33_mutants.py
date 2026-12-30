#!/usr/bin/env python3
"""
Hostile mutant suite (M1..M8) testing BOTH the independent V2 Arb checker
and the producer's experiments/F33_torus_cert/E1/check_cert.py.
"""
from __future__ import annotations

import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v2_f33_independent_checker as v2

REPO = Path(__file__).resolve().parents[3]
BASE_CERT = REPO / "experiments/F33_torus_cert/E1/certs/cert_nacl_2.285.json"
PLANT_CERT = REPO / "experiments/F33_torus_cert/E1/certs/cert_nacl_2.245.json"
PROD_CHECKER = REPO / "experiments/F33_torus_cert/E1/check_cert.py"
PY = sys.executable


def make_mixed_axis_mutant(data: dict) -> dict:
    """
    Find a sibling leaf pair P+[2*a] and P+[2*a+1] inside the safe coarse region
    (starting with [0, 1], i.e. theta_2 in [pi/2, pi] where |Z| is huge) and
    replace P+[2*a+1] with P+[2*b] where b != a.
    Result: STILL prefix-free, STILL exact Kraft sum == 1, STILL passes numeric
    margin on every leaf, YET DOES NOT COVER THE TORUS (missing half-box P+[2*a+1])!
    """
    mut = copy.deepcopy(data)
    leaves = mut["leaves"]
    dim = mut["dim"]
    index_map = {tuple(p): i for i, p in enumerate(leaves)}
    for i, p in enumerate(leaves):
        if len(p) >= 3 and p[0] == 0 and p[1] == 1 and (p[-1] & 1) == 0:
            sib = tuple(p[:-1] + [p[-1] + 1])
            if sib in index_map:
                j = index_map[sib]
                a = p[-1] >> 1
                b = (a + 1) % dim
                # Ensure P + [2*b] is not already in tree
                cand = p[:-1] + [2 * b]
                if tuple(cand) not in index_map:
                    leaves[j] = cand
                    return mut
    raise RuntimeError("Could not locate suitable sibling pair for M4")


def run_prod(cert_path: Path, s1: str, s2: str, extra: list[str] | None = None, mat: str = "nacl") -> tuple[int, str]:
    cmd = [PY, "-I", str(PROD_CHECKER), mat, str(cert_path), s1, s2] + (extra or [])
    p = subprocess.run(cmd, cwd=str(REPO), capture_output=True, text=True, timeout=60)
    out = (p.stdout + "\n" + p.stderr).strip()
    return p.returncode, out


def main() -> int:
    run_producer = "--with-producer" in sys.argv
    base = json.loads(BASE_CERT.read_text(encoding="utf-8"))
    r3_cache: dict = {}

    with tempfile.TemporaryDirectory(prefix="f33_mutants_") as td:
        tdir = Path(td)

        def write_mut(name: str, obj: dict) -> Path:
            p = tdir / f"{name}.json"
            p.write_text(json.dumps(obj), encoding="utf-8")
            return p

        # Prepare mutant JSONs
        m1 = copy.deepcopy(base)
        m1["leaves"].pop()
        p_m1 = write_mut("M1_drop_leaf", m1)

        m2 = copy.deepcopy(base)
        m2["leaves"].append(list(m2["leaves"][0]))
        p_m2 = write_mut("M2_duplicate_leaf", m2)

        m3 = copy.deepcopy(base)
        m3["leaves"][0] = m3["leaves"][0][:-1]
        p_m3 = write_mut("M3_prefix_collision", m3)

        m4 = make_mixed_axis_mutant(base)
        p_m4 = write_mut("M4_mixed_axis_overlap_kraft1", m4)

        m7 = copy.deepcopy(base)
        m7["leaves"][0][0] = 2 * m7["dim"]
        p_m7 = write_mut("M7_oob_axis_step", m7)

        m8 = copy.deepcopy(base)
        m8["material"] = "col"
        p_m8 = write_mut("M8_material_mismatch", m8)

        cases = [
            ("M0_genuine_control", BASE_CERT, "2.28", "2.29", False, "nacl", True, []),
            ("M1_drop_leaf", p_m1, "2.28", "2.29", False, "nacl", False, []),
            ("M2_duplicate_leaf", p_m2, "2.28", "2.29", False, "nacl", False, []),
            ("M3_prefix_collision", p_m3, "2.28", "2.29", False, "nacl", False, []),
            ("M4_mixed_axis_overlap_kraft1", p_m4, "2.28", "2.29", False, "nacl", False, []),
            ("M5_plant_zero_a1", PLANT_CERT, "2.24", "2.25", True, "nacl", False, ["--plant"]),
            ("M6_shift_strip_below_2.20", BASE_CERT, "2.20", "2.21", False, "nacl", False, []),
            ("M7_oob_axis_step", p_m7, "2.28", "2.29", False, "nacl", False, []),
            ("M8_material_mismatch", p_m8, "2.28", "2.29", False, "nacl", False, []),
        ]

        summary = []
        for name, cpath, s1, s2, plant, mat, expect_cert, prod_extra in cases:
            v2_res = v2.verify_cert_strip(cpath, s1, s2, r3_cache, mat, plant_zero_a1=plant, domain="0_2pi")
            v2_cert = bool(v2_res.get("certified", False))
            v2_reason = v2_res.get("reason") or f"failed={v2_res.get('n_failed')},worst_lo={v2_res.get('worst_margin_lower_str')}"
            v2_ok = (v2_cert == expect_cert)

            entry = {
                "mutant": name,
                "expect_certified": expect_cert,
                "v2_certified": v2_cert,
                "v2_pass_gate": v2_ok,
                "v2_detail": v2_reason,
            }

            if run_producer:
                rc, pout = run_prod(cpath, s1, s2, prod_extra, mat)
                first_line = pout.splitlines()[-1] if pout else ""
                entry["prod_rc"] = rc
                entry["prod_out_tail"] = pout[-400:]
                # Note: for --plant, producer expects rc=0 ONLY when C3 succeeds (i.e. NOT certified)
                print(f"{name:30s} | V2_cert={str(v2_cert):5s} (gate={'OK' if v2_ok else 'FAIL'}) [{v2_reason}] | PROD rc={rc} | {first_line[:110]}", flush=True)
            else:
                print(f"{name:30s} | V2_cert={str(v2_cert):5s} (gate={'OK' if v2_ok else 'FAIL'}) [{v2_reason}]", flush=True)
            summary.append(entry)

        out_json = Path(__file__).resolve().parent / "mutant_results.json"
        out_json.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

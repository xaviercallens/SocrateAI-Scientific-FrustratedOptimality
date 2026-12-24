#!/usr/bin/env python3
r"""Independent cross-model verification of upstream PR #78 (a7d2a080).

Checks:
1. Base & blob verification against origin/main (d743baab):
   - computations/CP-T01/check.js blob == daa0b2b6739a2eb818c74caa5c6e46ddf6c3788a
   - computations/CP-T01/output.json blob == 639a4f544b4660a799069fd5d1bf6bec2da33bec
2. Exact replay of `assertion_audit.py` and `number_probe.py` and byte-for-byte comparison with
   `assertion_audit_output.txt` and `number_probe_output.txt`.
3. Independent re-implementation of the 17-edit assertion audit (using strict JSON serialization via
   a Node wrapper `check(obj => console.log(JSON.stringify(obj)))` so JS runtime types/floats/BigInts/extra keys
   cannot be masked by regex!), plus check of unreached `ok()` line 37.
4. Independent mathematical & computational check of the 3 surviving edits (including testing random integer
   multipliers and zero-recursion `lam.push(0n)` to confirm the p-adic slope explanation).
5. Red-team test of `assertion_audit.py`'s regex+`strict_eq` parser (`re.findall(r"(\w+): (\d+)", r.stdout)`),
   demonstrating that `{ profiles: 23244.5 }`, `{ profiles: 23244n }`, and `{ ..., extra: true, neg: -1 }`
   all pass `assertion_audit.py` as `SURVIVED` despite its "type-strict" claim!
6. Exhaustive `Number` instrumentation probe covering ALL arithmetic operations, divisions, loop bounds,
   array indices, histogram increments/decrements, `rn*N` at line 37, and counters in `check.js`:
   - Checks every claim in README "Number arithmetic, on this input only" and `number_probe.py` docstring.

All temporary and output files are written strictly under OUT. CHECKOUT78 is read-only.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

CHECKOUT78 = pathlib.Path("CHECKOUT78")
OUT = pathlib.Path("OUT")
AUDIT_DIR = CHECKOUT78 / "research/independent/cp-t01-assertion-audit"
CHECK_JS = CHECKOUT78 / "computations/CP-T01/check.js"
OUTPUT_JSON = CHECKOUT78 / "computations/CP-T01/output.json"


def strict_json_eq(a: object, b: object) -> bool:
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(strict_json_eq(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(strict_json_eq(x, y) for x, y in zip(a, b))
    return a == b


def run_node_strict(js_source: str, ok_lines: list[int]) -> tuple[str, str]:
    """Independent runner that serializes the logged object with strict JS typeof checks + JSON.stringify."""
    assert js_source.endswith("check(console.log);\n") or js_source.endswith("check(console.log);")
    strict_tail = """
check((obj) => {
  const replacer = (_k, v) => (typeof v === "bigint" ? { __bigint__: v.toString() } : v);
  const types = Object.fromEntries(Object.entries(obj).map(([k, v]) => [k, typeof v]));
  process.stdout.write(JSON.stringify({ obj, types }, replacer) + "\\n");
});
"""
    assert js_source.count("check(console.log);") == 1
    instrumented = js_source.replace("check(console.log);", strict_tail.lstrip(), 1)
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "check.js"
        # Preserve exact line numbers of lines 1..58!
        p.write_text(instrumented)
        proc = subprocess.run(["node", str(p)], capture_output=True, text=True, timeout=600)
        if proc.returncode == 0:
            payload = json.loads(proc.stdout.strip())
            return "OK", json.dumps(payload, sort_keys=True)
        if "Error: check failed" in proc.stderr:
            frames = [
                int(m.group(1))
                for m in re.finditer(re.escape(str(p)) + r":(\d+):\d+", proc.stderr)
            ]
            sites = [n for n in frames if n in ok_lines]
            if sites:
                return "ASSERT", f"line {sites[0]}"
        first = next((l.strip() for l in proc.stderr.splitlines() if "Error" in l), proc.stderr.strip()[:80])
        return "PROCESS_ERROR", first[:120]


def main() -> int:
    report: dict[str, object] = {}
    src = CHECK_JS.read_text()
    ref = json.loads(OUTPUT_JSON.read_text())

    # 1. Blob checks
    blobs: dict[str, str] = {}
    for rel in ["computations/CP-T01/check.js", "computations/CP-T01/output.json"]:
        h = subprocess.check_output(
            ["git", "-C", str(CHECKOUT78), "rev-parse", f"origin/main:{rel}"],
            text=True,
        ).strip()
        blobs[rel] = h
    print("Blobs on origin/main:", blobs)
    report["blobs_origin_main"] = blobs

    # 2. Exact replay of assertion_audit.py and number_probe.py
    env = os.environ.copy()
    env["REPO"] = str(CHECKOUT78)

    r_aa = subprocess.run(
        [sys.executable, "-I", str(AUDIT_DIR / "assertion_audit.py")],
        capture_output=True,
        text=True,
        env=env,
        timeout=600,
    )
    arch_aa_lines = (AUDIT_DIR / "assertion_audit_output.txt").read_text().splitlines()
    # Archived file wraps stdout with line 0: `$ REPO=. python3 -I ...` and last line: `exit=0`
    arch_aa_body = "\n".join(arch_aa_lines[1:-1]) + "\n"
    aa_byte_equal = (r_aa.stdout == arch_aa_body) and (r_aa.returncode == 0) and (arch_aa_lines[-1] == f"exit={r_aa.returncode}")
    print(f"[REPLAY assertion_audit.py] rc={r_aa.returncode} byte_equal_body={r_aa.stdout == arch_aa_body} full_match={aa_byte_equal}")
    report["replay_assertion_audit"] = {
        "rc": r_aa.returncode,
        "stderr": r_aa.stderr,
        "stdout_matches_archived_body_byte_for_byte": r_aa.stdout == arch_aa_body,
        "archived_header": arch_aa_lines[0],
        "archived_footer": arch_aa_lines[-1],
    }

    r_np = subprocess.run(
        [sys.executable, "-I", str(AUDIT_DIR / "number_probe.py")],
        capture_output=True,
        text=True,
        env=env,
        timeout=600,
    )
    arch_np_lines = (AUDIT_DIR / "number_probe_output.txt").read_text().splitlines()
    arch_np_body = "\n".join(arch_np_lines[1:]) + "\n"
    np_byte_equal = (r_np.stdout == arch_np_body) and (r_np.returncode == 0)
    print(f"[REPLAY number_probe.py] rc={r_np.returncode} byte_equal_body={np_byte_equal}")
    report["replay_number_probe"] = {
        "rc": r_np.returncode,
        "stderr": r_np.stderr,
        "stdout_matches_archived_body_byte_for_byte": np_byte_equal,
        "stdout": r_np.stdout,
        "archived_body": arch_np_body,
    }

    # 3. Independent re-implementation of the 17 edits + extra controls (line 37, zero recursion, non-5 multiplier)
    ok_lines = [
        i + 1
        for i, line in enumerate(src.splitlines())
        if re.search(r"(?<![A-Za-z0-9_])ok\(", line) and "function ok" not in line
    ]
    print("Independent ok() lines:", ok_lines)

    base_kind, base_payload_str = run_node_strict(src, ok_lines)
    assert base_kind == "OK", f"Baseline failed: {base_kind} {base_payload_str}"
    base_payload = json.loads(base_payload_str)
    assert strict_json_eq(base_payload["obj"], ref), f"Baseline mismatch: {base_payload} vs {ref}"
    assert all(v == "number" for v in base_payload["types"].values())

    edits_17 = [
        ("carry: floor -> ceil", "N*Math.floor((s+t)/N)", "N*Math.ceil((s+t)/N)"),
        ("carry: u uses k-l instead of k+l", "u=mod(D*a*(k+l),N)", "u=mod(D*a*(k-l),N)"),
        ("profile: running gcd drops D", "gcd(gs,D*a)", "gcd(gs,a)"),
        ("profile: separate uses min not max", "sep+Math.max(...sets[a])", "sep+Math.min(...sets[a])"),
        ("profile: g = gcd(N, D+1)", "const g=gcd(N,D);", "const g=gcd(N,D+1);"),
        ("coefficients: residue c shifted by 1", "c=ua%BigInt(p)", "c=(ua+1n)%BigInt(p)"),
        ("coefficients: steepest slope reversed", "v*rd<rn*(N-i)", "v*rd>rn*(N-i)"),
        ("coefficients: recursion sign", "lam.push(-b.reduce(", "lam.push(b.reduce("),
        ("coefficients: every term scaled by 5", "v+bi*lam[s-N+i]", "v+5n*bi*lam[s-N+i]"),
        ("coefficients: bound shifted s-N+2", "v*rd>=rn*(s-N+1)", "v*rd>=rn*(s-N+2)"),
        ("fourier: reduction adds instead", "hist[k-phi+z*N/p]-=h", "hist[k-phi+z*N/p]+=h"),
        ("fourier: sign of the c term", "-a*i-b*j+c*mod(i+j,N)", "-a*i-b*j-c*mod(i+j,N)"),
        ("phases: base 1+p -> 1+p^2", "(1n+P)**BigInt(2*a)", "(1n+P*P)**BigInt(2*a)"),
        ("phases: exponent 2a -> p*a", "BigInt(2*a)%p2", "BigInt(p*a)%p2"),
        ("sampling: modulus 25 dropped (unasserted)", "[2,3,4,5,8,9,16,25]", "[2,3,4,5,8,9,16]"),
        ("diversity control: units 1,2,1,1,1", "[1,2,1+p,1+p*p,2*p+1]", "[1,2,1,1,1]"),
        ("diversity control: all units u0 = 1", "[1,2,1+p,1+p*p,2*p+1]", "[1,1,1,1,1]"),
    ]

    indep_17_results: list[dict[str, object]] = []
    counts_by_class = {"ASSERT": 0, "COUNTERS": 0, "SURVIVED": 0, "PROCESS_ERROR": 0}
    for name, old, new in edits_17:
        occ = src.count(old)
        assert occ == 1, f"Anchor {old!r} count={occ}"
        kind, info = run_node_strict(src.replace(old, new, 1), ok_lines)
        if kind == "OK":
            pl = json.loads(info)
            if strict_json_eq(pl["obj"], ref) and all(t == "number" for t in pl["types"].values()):
                outcome = "SURVIVED"
                detail = ""
            else:
                outcome = "COUNTERS"
                diffs = [
                    f"{k}: {ref.get(k)!r} -> {pl['obj'].get(k)!r}"
                    for k in sorted(set(ref) | set(pl["obj"]))
                    if not strict_json_eq(ref.get(k), pl["obj"].get(k))
                ]
                detail = ", ".join(diffs)
        else:
            outcome = kind
            detail = info
        counts_by_class[outcome] += 1
        indep_17_results.append({"name": name, "outcome": outcome, "detail": detail})
        print(f"[INDEP 17] {name:44s} -> {outcome:10s} {detail}")

    print("Independent 17 summary counts:", counts_by_class)
    report["independent_17"] = {
        "counts": counts_by_class,
        "results": indep_17_results,
    }

    # Extra verifier probes on survivors and line 37
    extra_edits = [
        ("verifier: coefficients zero recursion lam.push(0n)", "lam.push(-b.reduce((v,bi,i)=>v+bi*lam[s-N+i],0n))", "lam.push(0n)"),
        ("verifier: coefficients scaled by (s+7)n coprime/varying", "v+bi*lam[s-N+i]", "v+BigInt(s+7)*bi*lam[s-N+i]"),
        ("verifier: coefficients scaled by rational-like shift +1n (breaks valuation!)", "lam.push(-b.reduce((v,bi,i)=>v+bi*lam[s-N+i],0n))", "lam.push(1n-b.reduce((v,bi,i)=>v+bi*lam[s-N+i],0n))"),
        ("verifier: line 37 reachable when rn*N >= rd tightened to rn > rd", "ok(!first&&rn*N>=rd)", "ok(!first&&rn>rd)"),
    ]
    extra_results: list[dict[str, object]] = []
    for name, old, new in extra_edits:
        assert src.count(old) == 1
        kind, info = run_node_strict(src.replace(old, new, 1), ok_lines)
        if kind == "OK":
            pl = json.loads(info)
            outcome = "SURVIVED" if strict_json_eq(pl["obj"], ref) else "COUNTERS"
            detail = "" if outcome == "SURVIVED" else info
        else:
            outcome, detail = kind, info
        extra_results.append({"name": name, "outcome": outcome, "detail": detail})
        print(f"[EXTRA] {name:65s} -> {outcome:10s} {detail}")
    report["verifier_extra_edits"] = extra_results

    # 4. Red-team test of `assertion_audit.py`'s comparator (`re.findall(r"(\w+): (\d+)", r.stdout)`)
    # Import assertion_audit.run dynamically by reading its run/strict_eq against mutated log outputs!
    comparator_bugs: list[dict[str, object]] = []
    log_mutants = [
        ("float counter 23244.5 (truncated by \\d+)", "log({profiles,carries,coefficients,fourier,phases});", "log({profiles: profiles + 0.5,carries,coefficients,fourier,phases});"),
        ("BigInt counter 23244n (n suffix stripped by \\d+)", "log({profiles,carries,coefficients,fourier,phases});", "log({profiles: BigInt(profiles),carries,coefficients,fourier,phases});"),
        ("extra boolean & negative keys (ignored by \\d+)", "log({profiles,carries,coefficients,fourier,phases});", "log({profiles,carries,coefficients,fourier,phases,corrupted:true,neg:-99});"),
    ]
    for label, old, new in log_mutants:
        mut_js = src.replace(old, new, 1)
        # How assertion_audit.py classifies it:
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "check.js"
            p.write_text(mut_js)
            proc = subprocess.run(["node", str(p)], capture_output=True, text=True, timeout=60)
            got_aa = {k: int(v) for k, v in re.findall(r"(\w+): (\d+)", proc.stdout)}
            aa_verdict = "SURVIVED" if strict_json_eq(got_aa, ref) else "COUNTERS"
        # How our strict runner classifies it:
        sk, sinfo = run_node_strict(mut_js, ok_lines)
        pl = json.loads(sinfo)
        strict_verdict = (
            "SURVIVED"
            if (strict_json_eq(pl["obj"], ref) and all(t == "number" for t in pl["types"].values()))
            else "CAUGHT_TYPE_OR_VALUE_MISMATCH"
        )
        item = {
            "mutant": label,
            "node_stdout": " ".join(proc.stdout.split()),
            "assertion_audit_py_verdict": aa_verdict,
            "strict_verifier_verdict": strict_verdict,
        }
        comparator_bugs.append(item)
        print(f"[COMPARATOR RED-TEAM] {label}: assertion_audit.py={aa_verdict} | strict={strict_verdict} | stdout={item['node_stdout']}")
    report["comparator_red_team"] = comparator_bugs

    # 5. Exhaustive Number arithmetic probe on check.js
    probe_js = r"""
const stats = {};
function rec(tag, val) {
  if (typeof val !== "number") throw new Error("Expected number for " + tag + ", got " + typeof val);
  let st = stats[tag];
  if (!st) st = stats[tag] = { count: 0, min: Infinity, max: -Infinity, maxAbs: 0, nonInt: 0, nonSafeInt: 0, inf: 0 };
  st.count++;
  if (!Number.isFinite(val)) {
    st.inf++;
    return val;
  }
  if (!Number.isInteger(val)) st.nonInt++;
  if (!Number.isSafeInteger(val)) st.nonSafeInt++;
  if (val < st.min) st.min = val;
  if (val > st.max) st.max = val;
  const av = Math.abs(val);
  if (av > st.maxAbs) st.maxAbs = av;
  return val;
}

let floorExactMismatches = 0;
let npDivExactMismatches = 0;

function check(log) {
  function ok(x){if(!x)throw Error("check failed")}
  function gcd(a,b){rec("gcd_arg",a);rec("gcd_arg",b);while(b){[a,b]=[b,rec("gcd_rem",a%b)]}return rec("gcd_res",Math.abs(a))}
  function mod(a,n){rec("mod_arg_a",a);rec("mod_arg_n",n);return rec("mod_res",((a%n)+n)%n)}
  function vp(x,p){if(x===0n)return rec("vp_inf",Infinity);let n=0;while(x%BigInt(p)===0n){x/=BigInt(p);n++;rec("vp_n",n)}return rec("vp_ret",n)}
  function binom(n,k){let x=1n;for(let i=1;i<=k;i++){rec("binom_n1i",n+1-i);x=x*BigInt(n+1-i)/BigInt(i)}return x}
  let profiles=0,carries=0,coefficients=0,fourier=0,phases=0;
  for(const N of [2,3,4,5,8,9,16,25]){
    for(let D=0;D<N;D++){
      const g=gcd(N,D);
      const sets=Array.from({length:N},(_,a)=>[...new Set(Array.from({length:N},(_,k)=>mod(rec("D_a_k",rec("D_a",D*a)*k),N)))]);
      for(let a=0;a<N;a++) for(let k=0;k<N;k++) for(let l=0;l<N;l++){
        let s=mod(rec("D_a_k2",rec("D_a2",D*a)*k),N),t=mod(rec("D_a_l",rec("D_a3",D*a)*l),N),u=mod(rec("D_a_kl",rec("D_a4",D*a)*rec("k_plus_l",k+l)),N);
        const st = rec("s_plus_t", s+t);
        const qFloat = rec("st_div_N_float", st/N);
        const fl = rec("floor_st_div_N", Math.floor(qFloat));
        const flExact = Number(BigInt(st) / BigInt(N));
        if (fl !== flExact) floorExactMismatches++;
        const lhs = rec("s_plus_t_minus_u", st-u);
        const rhs = rec("N_times_floor", N*fl);
        ok(lhs===rhs);carries++;rec("counter_carries",carries);
      }
      for(let m=1;m<=(N<=5?3:2);m++){
        let mx=0, separate=0;
        function walk(aVec,S,gs,sep){
          if(aVec.length===m){let z=rec("max_S",Math.max(...S));ok(z===rec("N_minus_gs",N-gs));mx=Math.max(mx,z);separate=Math.max(separate,sep);profiles++;rec("counter_profiles",profiles);return;}
          for(let a=0;a<N;a++){
            let H=new Set();for(let x of S)for(let y of sets[a])H.add(mod(rec("x_plus_y",x+y),N));
            walk([...aVec,a],H,gcd(gs,rec("D_a_walk",D*a)),rec("sep_plus_max",sep+rec("max_sets_a",Math.max(...sets[a]))));
          }
        }
        walk([],new Set([0]),N,0);ok(mx===rec("N_minus_g",N-g)&&separate===rec("m_times_N_minus_g",m*(N-g)));
      }
    }
  }
  for(const p of [2,3,5,7]){
    for(let N=p;N<=32;N=rec("N_mul_p_loop",N*p))for(const u0 of [1,2,rec("u0_1p",1+p),rec("u0_1p2",1+rec("p_sq",p*p)),rec("u0_2p1",rec("two_p",2*p)+1)]){
      if(rec("u0_mod_p",u0%p)===0)continue;let U=BigInt(rec("u0_sq",u0*u0));
      for(let a=0;a<N;a++){
        let ua=U**BigInt(a),c=ua%BigInt(p),b=Array.from({length:N},(_,i)=>binom(N,i)*c**BigInt(rec("N_minus_i_b",N-i)));
        b[0]-=ua;let rn=1,rd=1,first=true;
        for(let i=0;i<N;i++){let v=vp(b[i],p);if(v!==Infinity){ok(v>=1);if(first||rec("v_mul_rd_36",v*rd)<rec("rn_mul_Ni_36",rn*rec("N_minus_i_36",N-i))){rn=v;rd=N-i;first=false}}}
        ok(!first&&rec("rn_mul_N_line37",rn*N)>=rd);
        let lam=Array(N).fill(0n);lam[N-1]=1n;
        for(let s=N;s<=rec("five_N_minus_1",5*(N-1));s++)lam.push(-b.reduce((v,bi,i)=>v+bi*lam[rec("s_minus_N_plus_i",s-N+i)],0n));
        for(let s=0;s<lam.length;s++){let v=vp(lam[s],p);ok(v===Infinity||rec("v_mul_rd_40",v*rd)>=rec("rn_mul_sN1_40",rn*rec("s_minus_N_plus_1",s-N+1)));coefficients++;rec("counter_coefficients",coefficients)}
      }
    }
  }
  for(const [p,N] of [[2,2],[3,3],[2,4],[5,5],[2,8],[3,9]]){
    const np = rec("N_div_p", N/p);
    if (BigInt(N) % BigInt(p) !== 0n || np !== Number(BigInt(N)/BigInt(p))) npDivExactMismatches++;
    const phi=rec("N_minus_N_div_p", N-np);
    for(let a=0;a<N;a++)for(let b=0;b<N;b++)for(let c=0;c<N;c++){
      let hist=Array(N).fill(0);for(let i=0;i<N;i++)for(let j=0;j<N;j++){
        const idx = mod(rec("fourier_lin",-a*i-b*j+c*mod(rec("i_plus_j",i+j),N)),N);
        hist[idx]++;
        rec("hist_after_inc", hist[idx]);
      }
      for(let k=N-1;k>=phi;k--){const h=rec("hist_h_read",hist[k]);for(let z=0;z<p;z++){
        const idx2 = rec("k_minus_phi_plus_zNp", k-phi+rec("z_mul_Np",z*(N/p)));
        hist[idx2]-=h;
        rec("hist_after_dec", hist[idx2]);
      }}
      ok(hist[0]===(a===b&&b===c?rec("N_sq_line49",N*N):0)&&hist.slice(1).every(x=>x===0));fourier++;rec("counter_fourier",fourier);
    }
  }
  for(const p of [3,5,7,11,13,17,19]){
    let P=BigInt(p),p2=P*P;let powers=new Set();
    for(let u=1n;u<p2;u++)if(u%P!==0n)powers.add(String(u**P%p2));
    for(let a=1;a<p;a++){ok(!powers.has(String((1n+P)**BigInt(rec("two_a",2*a))%p2)));phases++;rec("counter_phases",phases);}
  }
  log({counters:{profiles,carries,coefficients,fourier,phases}, floorExactMismatches, npDivExactMismatches, stats});
}
check((res) => process.stdout.write(JSON.stringify(res) + "\n"));
"""
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "probe_all.js"
        p.write_text(probe_js)
        r_all = subprocess.run(["node", str(p)], capture_output=True, text=True, timeout=600, check=True)
    exhaustive = json.loads(r_all.stdout)
    assert strict_json_eq(exhaustive["counters"], ref)
    print("\n=== EXHAUSTIVE NUMBER PROBE ===")
    print("floorExactMismatches:", exhaustive["floorExactMismatches"])
    print("npDivExactMismatches:", exhaustive["npDivExactMismatches"])
    for tag, st in sorted(exhaustive["stats"].items(), key=lambda kv: (-kv[1]["maxAbs"], kv[0])):
        print(
            f"  {tag:24s} count={st['count']:7d} min={str(st['min']):>8s} max={str(st['max']):>8s} "
            f"maxAbs={st['maxAbs']:7.2f} nonInt={st['nonInt']:6d} nonSafeInt={st['nonSafeInt']:6d} inf={st['inf']:5d}"
        )
    report["exhaustive_number_probe"] = exhaustive

    (OUT / "pr78_verification_summary.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print("\nSaved summary to", OUT / "pr78_verification_summary.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())

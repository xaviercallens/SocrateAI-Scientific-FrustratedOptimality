#!/usr/bin/env python3
"""Independent V2 audit, reimplementation, and exhaustive Number probe for upstream PR #78 (CP-T01).

Read-only with respect to the repository and upstream checkouts; all temporary
JS files are created inside a TemporaryDirectory.
"""
import difflib
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time

CHECKOUT78 = pathlib.Path("/tmp/review_pr67_pr78/checkout78")
PR78_DIR = CHECKOUT78 / "research/independent/cp-t01-assertion-audit"
CHECK_JS = CHECKOUT78 / "computations/CP-T01/check.js"
OUTPUT_JSON = CHECKOUT78 / "computations/CP-T01/output.json"


def run_cmd(cmd, cwd, env=None):
    t0 = time.monotonic()
    r = subprocess.run(
        ["nice", "-n", "19"] + cmd,
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        timeout=600,
    )
    return r.returncode, time.monotonic() - t0, r.stdout, r.stderr


def step1_verbatim_replay():
    print("\n--- STEP 1: VERBATIM REPLAY OF PR #78 SCRIPTS vs ARCHIVED OUTPUTS ---")
    env = os.environ.copy()
    env["REPO"] = str(CHECKOUT78)

    # 1a. assertion_audit.py
    rc, dt, out, err = run_cmd(
        ["python3", "-I", str(PR78_DIR / "assertion_audit.py")],
        cwd=CHECKOUT78,
        env=env,
    )
    print(f"[assertion_audit.py] rc={rc} elapsed={dt:.2f}s stderr_bytes={len(err)}")
    if err:
        print("  STDERR:", err)
    arch_aa = (PR78_DIR / "assertion_audit_output.txt").read_text()
    # Archived file wraps command on line 1 and `exit=0` on final line
    arch_aa_body = "\n".join(arch_aa.splitlines()[1:-1]) + "\n"
    if out == arch_aa_body:
        print("  BYTE-FOR-BYTE MATCH (body excluding command/exit wrapper): EXACT IDENTICAL")
    else:
        print("  DIFF vs assertion_audit_output.txt body:")
        for d in difflib.unified_diff(
            arch_aa_body.splitlines(), out.splitlines(), fromfile="archived", tofile="replayed", lineterm=""
        ):
            print("   ", d)

    # 1b. number_probe.py
    rc2, dt2, out2, err2 = run_cmd(
        ["python3", "-I", str(PR78_DIR / "number_probe.py")],
        cwd=CHECKOUT78,
        env=env,
    )
    print(f"[number_probe.py] rc={rc2} elapsed={dt2:.2f}s stderr_bytes={len(err2)}")
    if err2:
        print("  STDERR:", err2)
    arch_np = (PR78_DIR / "number_probe_output.txt").read_text()
    arch_np_body = "\n".join(arch_np.splitlines()[1:]) + "\n"
    if out2 == arch_np_body:
        print("  BYTE-FOR-BYTE MATCH (body excluding command line): EXACT IDENTICAL")
    else:
        print("  DIFF vs number_probe_output.txt body:")
        for d in difflib.unified_diff(
            arch_np_body.splitlines(), out2.splitlines(), fromfile="archived", tofile="replayed", lineterm=""
        ):
            print("   ", d)


def run_independent_js(src_text, ref_counters):
    """Run check.js with a true JS type-strict JSON logger (not regex on console.log)."""
    # Replace the final `check(console.log);` with a strict JSON + typeof emitter, keeping line numbers 1..58 intact!
    lines = src_text.splitlines()
    assert lines[-1].strip() == "check(console.log);", f"unexpected last line: {lines[-1]!r}"
    wrapper = (
        'check(obj => {'
        'const types = {}; const safe = {};'
        'for (const [k, v] of Object.entries(obj)) {'
        '  types[k] = typeof v;'
        '  safe[k] = (typeof v === "number") && Number.isSafeInteger(v);'
        '}'
        'const safeObj = Object.fromEntries(Object.entries(obj).map(([k, v]) => [k, typeof v === "bigint" ? v.toString() + "n" : v]));'
        'console.log(JSON.stringify({values: safeObj, types, safe}));'
        '});'
    )
    patched = "\n".join(lines[:-1] + [wrapper]) + "\n"
    ok_lines = {
        i + 1
        for i, ln in enumerate(lines)
        if re.search(r"(?<![A-Za-z0-9_])ok\(", ln) and "function ok" not in ln
    }
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td) / "check.js"
        p.write_text(patched)
        rc, dt, out, err = run_cmd(["node", str(p)], cwd=td)
        if rc == 0:
            payload = json.loads(out.strip())
            vals = payload["values"]
            types = payload["types"]
            safe = payload["safe"]
            all_num_safe = all(types.get(k) == "number" and safe.get(k) is True for k in vals)
            exact_match = (
                all_num_safe
                and set(vals.keys()) == set(ref_counters.keys())
                and all(vals[k] == ref_counters[k] for k in ref_counters)
            )
            if exact_match:
                return "SURVIVED", "", dt
            diffs = []
            for k in sorted(set(ref_counters) | set(vals)):
                if ref_counters.get(k) != vals.get(k) or types.get(k) != "number" or not safe.get(k):
                    diffs.append(f"{k}:{ref_counters.get(k)}->{vals.get(k)}({types.get(k)},safe={safe.get(k)})")
            return "COUNTERS", ", ".join(diffs), dt
        # Non-zero exit: check for `Error: check failed` and stack frame inside check.js
        if "Error: check failed" in err:
            frames = [int(m.group(1)) for m in re.finditer(re.escape(str(p)) + r":(\d+):\d+", err)]
            # First frame is inside `function ok` (line 3), second frame is the caller `ok(...)` line
            ok_frames = [f for f in frames if f in ok_lines]
            if ok_frames:
                return "ASSERT", f"line {ok_frames[0]} (stack={frames[:4]})", dt
        first_err = next((l.strip() for l in err.splitlines() if "Error" in l), err.strip()[:80])
        return "PROCESS ERROR", first_err, dt


def step2_independent_edit_audit():
    print("\n--- STEP 2: INDEPENDENT REIMPLEMENTATION OF ALL 17 EDITS + 5 EXTRA ADVERSARIAL EDITS ---")
    src = CHECK_JS.read_text()
    ref = json.loads(OUTPUT_JSON.read_text())

    st0, det0, dt0 = run_independent_js(src, ref)
    print(f"Baseline (true JS typeof+isSafeInteger+JSON): {st0} {det0} ({dt0:.2f}s)")
    assert st0 == "SURVIVED", f"Baseline failed: {st0} {det0}"

    # All 17 edits from PR #78 (independently executed with our own runner)
    edits_17 = [
        ("01 carry: floor -> ceil",                "N*Math.floor((s+t)/N)", "N*Math.ceil((s+t)/N)"),
        ("02 carry: u uses k-l instead of k+l",    "u=mod(D*a*(k+l),N)", "u=mod(D*a*(k-l),N)"),
        ("03 profile: running gcd drops D",        "gcd(gs,D*a)", "gcd(gs,a)"),
        ("04 profile: separate uses min not max",  "sep+Math.max(...sets[a])", "sep+Math.min(...sets[a])"),
        ("05 profile: g = gcd(N, D+1)",            "const g=gcd(N,D);", "const g=gcd(N,D+1);"),
        ("06 coefficients: residue c shifted +1",  "c=ua%BigInt(p)", "c=(ua+1n)%BigInt(p)"),
        ("07 coefficients: steepest slope rev",    "v*rd<rn*(N-i)", "v*rd>rn*(N-i)"),
        ("08 coefficients: recursion sign",        "lam.push(-b.reduce(", "lam.push(b.reduce("),
        ("09 coefficients: every term *5",         "v+bi*lam[s-N+i]", "v+5n*bi*lam[s-N+i]"),
        ("10 coefficients: bound shifted s-N+2",   "v*rd>=rn*(s-N+1)", "v*rd>=rn*(s-N+2)"),
        ("11 fourier: reduction adds instead",     "hist[k-phi+z*N/p]-=h", "hist[k-phi+z*N/p]+=h"),
        ("12 fourier: sign of c term",             "-a*i-b*j+c*mod(i+j,N)", "-a*i-b*j-c*mod(i+j,N)"),
        ("13 phases: base 1+p -> 1+p^2",           "(1n+P)**BigInt(2*a)", "(1n+P*P)**BigInt(2*a)"),
        ("14 phases: exponent 2a -> p*a",          "BigInt(2*a)%p2", "BigInt(p*a)%p2"),
        ("15 sampling: modulus 25 dropped",        "[2,3,4,5,8,9,16,25]", "[2,3,4,5,8,9,16]"),
        ("16 diversity: units 1,2,1,1,1",          "[1,2,1+p,1+p*p,2*p+1]", "[1,2,1,1,1]"),
        ("17 diversity: all units u0 = 1",         "[1,2,1+p,1+p*p,2*p+1]", "[1,1,1,1,1]"),
    ]
    for name, old, new in edits_17:
        assert src.count(old) == 1, f"anchor count != 1 for {name}"
        st, det, dt = run_independent_js(src.replace(old, new, 1), ref)
        print(f"  {name:<40s} -> {st:<10s} {det} ({dt:.2f}s)")

    # Extra adversarial edits (beyond PR #78)
    print("\n  -- EXTRA ADVERSARIAL EDITS (TESTING LINE 37, ZERO-TAIL, NON-CONSTANT MULTIPLIERS, TYPE-STRICT BUG) --")
    extra_edits = [
        ("E18 line37 reach: b.fill(0n) (!first)",     "b[0]-=ua;", "b.fill(0n);"),
        ("E19 line37 reach: rn*N>=rd -> rn*N>rd",     "ok(!first&&rn*N>=rd);", "ok(!first&&rn*N>rd);"),
        ("E20 trivial zero-tail: lam.push(0n)",       "lam.push(-b.reduce((v,bi,i)=>v+bi*lam[s-N+i],0n))", "lam.push(0n)"),
        ("E21 non-const mult: (s+i+7)*bi*lam",        "v+bi*lam[s-N+i]", "v+BigInt(s+i+7)*bi*lam[s-N+i]"),
        ("E22 counter float corruption (+0.5)",       "log({profiles,carries,coefficients,fourier,phases});",
         "log({profiles:profiles+0.5,carries,coefficients,fourier,phases});"),
        ("E23 counter BigInt corruption (BigInt)",    "log({profiles,carries,coefficients,fourier,phases});",
         "log({profiles:BigInt(profiles),carries,coefficients,fourier,phases});"),
    ]
    for name, old, new in extra_edits:
        assert src.count(old) == 1, f"anchor count != 1 for {name}"
        st, det, dt = run_independent_js(src.replace(old, new, 1), ref)
        print(f"  {name:<40s} -> {st:<10s} {det} ({dt:.2f}s)")

    # Specifically test PR #78's own `assertion_audit.py` parser against E22 and E23!
    print("\n  -- TESTING PR #78 assertion_audit.py REGEX PARSER ON E22 (float 23244.5) AND E23 (BigInt 23244n) --")
    sys.path.insert(0, str(PR78_DIR))
    os.environ["REPO"] = str(CHECKOUT78)
    # Don't import assertion_audit directly since it runs on import; instead execute its exact run() logic!
    for label, repl in [
        ("E22 float +0.5", "log({profiles:profiles+0.5,carries,coefficients,fourier,phases});"),
        ("E23 BigInt",     "log({profiles:BigInt(profiles),carries,coefficients,fourier,phases});"),
    ]:
        mut = src.replace("log({profiles,carries,coefficients,fourier,phases});", repl, 1)
        with tempfile.TemporaryDirectory() as td:
            p = pathlib.Path(td) / "check.js"
            p.write_text(mut)
            rc, dt, out, err = run_cmd(["node", str(p)], cwd=td)
            got_pr78 = {k: int(v) for k, v in re.findall(r"(\w+): (\d+)", out)}
            same = (got_pr78 == ref)
            print(f"    {label}: raw_stdout={out.strip()!r} -> PR78 regex parses as {got_pr78} -> equals REF? {same}")


def step3_exhaustive_number_probe():
    print("\n--- STEP 3: EXHAUSTIVE INDEPENDENT NUMBER PROBE (EVERY NUMBER EXPRESSION IN check.js) ---")
    # Build a fully instrumented JS program directly from check.js that tracks EVERY Number expression
    # by name, plus checks EVERY division against exact BigInt arithmetic and checks line 37 tautology.
    instrumented_js = r"""
const stats = Object.create(null);
let floorChecks = 0, floorMismatches = 0, nonIntQuotients = 0;
let exactDivChecks = 0, exactDivMismatches = 0;
let line37Count = 0, line37Tight = 0, line37ImpliedByLine36 = 0;

function rec(tag, v) {
  if (typeof v !== "number") throw Error("NOT_NUMBER " + tag + " " + typeof v);
  let s = stats[tag];
  if (!s) s = stats[tag] = {count: 0, min: Infinity, max: -Infinity, maxAbs: 0, nonSafeInt: 0, infCount: 0, nonIntSample: null};
  s.count++;
  if (v === Infinity || v === -Infinity) { s.infCount++; return v; }
  if (!Number.isSafeInteger(v)) {
    s.nonSafeInt++;
    if (s.nonIntSample === null) s.nonIntSample = v;
  }
  if (v < s.min) s.min = v;
  if (v > s.max) s.max = v;
  const av = Math.abs(v);
  if (av > s.maxAbs) s.maxAbs = av;
  return v;
}

function check(log) {
  function ok(x){if(!x)throw Error("check failed")}
  function gcd(a,b){rec("gcd_arg",a);rec("gcd_arg",b);while(b){[a,b]=[b,rec("gcd_rem",a%b)]}return rec("gcd_ret",Math.abs(a))}
  function mod(a,n){rec("mod_arg_a",a);rec("mod_arg_n",n);return rec("mod_ret",((a%n)+n)%n)}
  function vp(x,p){if(x===0n)return rec("vp_ret",Infinity);let n=0;while(x%BigInt(p)===0n){x/=BigInt(p);n=rec("vp_n",n+1)}return rec("vp_ret",n)}
  function binom(n,k){let x=1n;for(let i=1;i<=k;i++)x=x*BigInt(rec("binom_n_plus_1_minus_i",n+1-i))/BigInt(i);return x}
  let profiles=0,carries=0,coefficients=0,fourier=0,phases=0;
  for(const N of [2,3,4,5,8,9,16,25]){
    for(let D=0;D<N;D++){
      const g=gcd(N,D);
      const sets=Array.from({length:N},(_,a)=>[...new Set(Array.from({length:N},(_,k)=>mod(rec("Dak_sets",D*a*k),N)))]);
      for(let a=0;a<N;a++) for(let k=0;k<N;k++) for(let l=0;l<N;l++){
        let s=mod(rec("Dak",D*a*k),N),t=mod(rec("Dal",D*a*l),N),u=mod(rec("Da_kl",D*a*rec("k_plus_l",k+l)),N);
        let st = rec("s_plus_t", s+t);
        let stu = rec("s_plus_t_minus_u", st-u);
        let qFloat = rec("quot_s_plus_t_div_N", st/N);
        if (!Number.isInteger(qFloat)) nonIntQuotients++;
        let fl = rec("floor_st_div_N", Math.floor(qFloat));
        let flBig = Number(BigInt(st) / BigInt(N));
        floorChecks++;
        if (fl !== flBig) floorMismatches++;
        let Nfl = rec("N_times_floor", N*fl);
        ok(stu===Nfl);carries=rec("counter_carries",carries+1);
      }
      for(let m=1;m<=(N<=5?3:2);m++){
        let mx=0, separate=0;
        function walk(aVec,S,gs,sep){
          if(aVec.length===m){let z=rec("walk_z",Math.max(...S));ok(z===rec("N_minus_gs",N-gs));mx=Math.max(mx,z);separate=Math.max(separate,sep);profiles=rec("counter_profiles",profiles+1);return;}
          for(let a=0;a<N;a++){
            let H=new Set();for(let x of S)for(let y of sets[a])H.add(mod(rec("x_plus_y",x+y),N));
            walk([...aVec,a],H,gcd(gs,rec("Da_walk",D*a)),rec("sep_plus_max",sep+Math.max(...sets[a])));
          }
        }
        walk([],new Set([0]),N,0);ok(mx===rec("N_minus_g",N-g)&&separate===rec("m_times_N_minus_g",m*(N-g)));
      }
    }
  }
  for(const p of [2,3,5,7]){
    for(let N=p;N<=32;N=rec("N_pow_p",N*p))for(const u0 of [1,2,rec("unit_1_plus_p",1+p),rec("unit_1_plus_p2",1+p*p),rec("unit_2p_plus_1",2*p+1)]){
      if(rec("u0_mod_p",u0%p)===0)continue;let U=BigInt(rec("u0_sq",u0*u0));
      for(let a=0;a<N;a++){
        let ua=U**BigInt(a),c=ua%BigInt(p),b=Array.from({length:N},(_,i)=>binom(N,i)*c**BigInt(rec("N_minus_i",N-i)));
        b[0]-=ua;let rn=1,rd=1,first=true;
        for(let i=0;i<N;i++){let v=vp(b[i],p);if(v!==Infinity){ok(v>=1);if(first||rec("slope36_v_rd",v*rd)<rec("slope36_rn_Nmi",rn*(N-i))){rn=v;rd=N-i;first=false}}}
        line37Count++;
        let rnN = rec("line37_rn_N", rn*N);
        if (!first && rn >= 1 && rd >= 1 && rd <= N) line37ImpliedByLine36++;
        if (rnN === rd) line37Tight++;
        ok(!first&&rnN>=rd);
        let lam=Array(N).fill(0n);lam[N-1]=1n;
        let smax = rec("smax_5_Nm1", 5*(N-1));
        for(let s=N;s<=smax;s++)lam.push(-b.reduce((v,bi,i)=>v+bi*lam[rec("lam_idx",s-N+i)],0n));
        for(let s=0;s<lam.length;s++){let v=vp(lam[s],p);ok(v===Infinity||rec("slope40_v_rd",v*rd)>=rec("slope40_rn_sNm1",rn*(s-N+1)));coefficients=rec("counter_coefficients",coefficients+1)}
      }
    }
  }
  for(const [p,N] of [[2,2],[3,3],[2,4],[5,5],[2,8],[3,9]]){
    const divNp = rec("N_div_p", N/p);
    exactDivChecks++;
    if (BigInt(N) % BigInt(p) !== 0n || BigInt(divNp) !== BigInt(N)/BigInt(p)) exactDivMismatches++;
    const phi=rec("phi_N_minus_Np", N-divNp);
    for(let a=0;a<N;a++)for(let b=0;b<N;b++)for(let c=0;c<N;c++){
      let hist=Array(N).fill(0);
      for(let i=0;i<N;i++)for(let j=0;j<N;j++){
        let expr = rec("fourier_lin", -a*i-b*j+c*mod(rec("i_plus_j",i+j),N));
        let idx = mod(expr, N);
        hist[idx] = rec("hist_inc", hist[idx] + 1);
      }
      for(let k=N-1;k>=phi;k--){
        const h=rec("hist_read_h", hist[k]);
        for(let z=0;z<p;z++){
          let zNp = rec("z_N_div_p", z*N/p);
          exactDivChecks++;
          if (BigInt(z*N) % BigInt(p) !== 0n || BigInt(zNp) !== BigInt(z*N)/BigInt(p)) exactDivMismatches++;
          let tidx = rec("hist_target_idx", k-phi+zNp);
          hist[tidx] = rec("hist_post_sub", hist[tidx] - h);
        }
      }
      let Nsq = rec("N_sq", N*N);
      rec("hist0_final", hist[0]);
      ok(hist[0]===(a===b&&b===c?Nsq:0)&&hist.slice(1).every(x=>x===0));fourier=rec("counter_fourier",fourier+1);
    }
  }
  for(const p of [3,5,7,11,13,17,19]){
    let P=BigInt(p),p2=P*P;let powers=new Set();
    for(let u=1n;u<p2;u++)if(u%P!==0n)powers.add(String(u**P%p2));
    for(let a=1;a<p;a++){ok(!powers.has(String((1n+P)**BigInt(rec("phases_2a",2*a))%p2)));phases=rec("counter_phases",phases+1);}
  }
  log({profiles,carries,coefficients,fourier,phases});
  console.error(JSON.stringify({
    stats, floorChecks, floorMismatches, nonIntQuotients,
    exactDivChecks, exactDivMismatches,
    line37Count, line37Tight, line37ImpliedByLine36
  }));
}
check(obj => console.log(JSON.stringify(obj)));
"""
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td) / "probe_all.js"
        p.write_text(instrumented_js)
        rc, dt, out, err = run_cmd(["node", str(p)], cwd=td)
        print(f"Exhaustive probe rc={rc} elapsed={dt:.2f}s")
        assert rc == 0, f"Probe failed: {err}"
        ref = json.loads(OUTPUT_JSON.read_text())
        got = json.loads(out.strip())
        print("Counters match output.json:", got == ref, got)
        data = json.loads(err.strip())
        print(f"Floor checks: {data['floorChecks']}, mismatches vs BigInt: {data['floorMismatches']}, non-integer binary64 quotients (s+t)/N: {data['nonIntQuotients']}")
        print(f"Exact integer division checks (N/p, z*N/p): {data['exactDivChecks']}, mismatches: {data['exactDivMismatches']}")
        print(f"Line 37 iterations: {data['line37Count']}, implied by line 36 (rn>=1 & 1<=rd<=N): {data['line37ImpliedByLine36']}, tight (rn*N == rd): {data['line37Tight']}")
        print("\nPer-expression Number statistics:")
        print(f"  {'tag':<26s} {'count':>10s} {'min':>8s} {'max':>8s} {'maxAbs':>8s} {'nonSafe':>8s} {'inf':>6s} sampleNonInt")
        overall_int_max = 0
        overall_noncounter_max = 0
        for tag in sorted(data["stats"]):
            s = data["stats"][tag]
            if s["nonSafeInt"] == 0 and s["maxAbs"] > overall_int_max:
                overall_int_max = s["maxAbs"]
            if s["nonSafeInt"] == 0 and not tag.startswith("counter_") and s["maxAbs"] > overall_noncounter_max:
                overall_noncounter_max = s["maxAbs"]
            print(
                f"  {tag:<26s} {s['count']:>10d} {str(s['min']):>8s} {str(s['max']):>8s} "
                f"{s['maxAbs']:>8.4g} {s['nonSafeInt']:>8d} {s['infCount']:>6d} {s['nonIntSample']}"
            )
        print(f"\nGlobal max |v| across ALL safe-integer Number expressions (incl. counters): {overall_int_max}")
        print(f"Global max |v| across ALL non-counter safe-integer Number expressions:    {overall_noncounter_max}")


def main():
    print(f"=== PR #78 INDEPENDENT AUDIT START: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} ===")
    step1_verbatim_replay()
    step2_independent_edit_audit()
    step3_exhaustive_number_probe()
    print(f"\n=== PR #78 INDEPENDENT AUDIT END: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} ===")


if __name__ == "__main__":
    main()

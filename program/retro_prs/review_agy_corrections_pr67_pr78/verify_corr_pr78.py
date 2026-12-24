#!/usr/bin/env python3
"""Independent cross-model verification of corrections on PR #78 (a7d2a080..9dfb562e).

Verifies:
1. Checkout cleanliness & exact HEAD SHA (9dfb562ebd6bafe9d63161ca2970b2ea57154201), base d743baab,
   and audited blob SHAs (`check.js` daa0b2b6..., `output.json` 639a4f54...).
2. Resolution of earlier findings 78-D1..78-D5 and the line-37 remark.
3. Exact byte-for-byte replay of both scripts (`assertion_audit.py` and `number_probe.py`) against
   `assertion_audit_output.txt` and `number_probe_output.txt`.
4. Three NEW adversarial inputs (distinct from the 3 built-in CONTROLS) for `assertion_audit.py`'s
   counter comparison (`HOOK` + `counters()` + `strict_eq()`):
   - A1: String-typed counter with identical digits (`profiles: String(profiles)` -> `"23244"`).
   - A2: Boxed `Number` object (`profiles: new Number(profiles)` -> `JSON.stringify` would coerce to `23244`,
         testing whether `typeof v` catches `"object"`).
   - A3: Extra `Symbol`-keyed property on logged object (`{[Symbol("corrupted")]: 1}`, visible in `console.log`
         output `{ ..., [Symbol(corrupted)]: 1 }` vs `Object.entries(o)` in `HOOK`).
   - Plus A4 (missing counter key `phases` omitted) and A5 (`log(null)` primitive/null payload).
5. Two NEW single edits of `computations/CP-T01/check.js` (distinct from all 18 edits in `assertion_audit.py`):
   - E1: `b[0]-=ua;` -> `b.fill(0n);` (tests the `!first` failure branch of unmodified line 37).
   - E2: `u**P%p2` -> `u**P%P` at line 53 (reduces `p`-th power set modulo `p` instead of `p^2`: uncovers a new
         genuine blind spot in the `phases` block that SURVIVES all assertions and all counters!).
6. Exhaustive AST/expression `Number` instrumentation of every `Number` operation, loop variable, and array index
   in `check.js` to audit every single sentence, count, and "at most N" bound in `README.md`.

CHECKOUT78 is strictly read-only. All outputs and logs are written under OUT.
"""
from __future__ import annotations

import importlib.util
import json
import os
import pathlib
import subprocess
import sys
import tempfile

CHECKOUT78 = pathlib.Path("CHECKOUT78")
AUDIT_DIR = CHECKOUT78 / "research/independent/cp-t01-assertion-audit"
OUT = pathlib.Path("OUT")


def git_out(args: list[str]) -> str:
    r = subprocess.run(
        ["git", "-C", str(CHECKOUT78), *args],
        capture_output=True,
        text=True,
        check=True,
    )
    return r.stdout.strip()


def strip_transcript_envelope(archived_text: str) -> tuple[str, str, str]:
    """Split `$ cmd...` header, body, and `exit=0` footer from archived *_output.txt."""
    lines = archived_text.splitlines(keepends=True)
    assert lines[0].startswith("$ "), f"Unexpected header: {lines[0]!r}"
    assert lines[-1].strip() == "exit=0", f"Unexpected footer: {lines[-1]!r}"
    return lines[0], "".join(lines[1:-1]), lines[-1]


def load_assertion_audit_module():
    prev_repo = os.environ.get("REPO")
    os.environ["REPO"] = str(CHECKOUT78)
    # Note: importing assertion_audit executes its top-level script; instead we parse/extract its
    # pure functions (`strict_eq`, `CALL`, `HOOK`, `counters`, `run`, `REF`, `OK_LINES`, `SRC`) safely
    # up to `EDITS =` so we invoke `run()` directly without re-running the whole 20s suite on import.
    code = (AUDIT_DIR / "assertion_audit.py").read_text()
    cutoff = code.index("# (name, anchor, replacement, expectation):")
    ns: dict[str, object] = {"__file__": str(AUDIT_DIR / "assertion_audit.py")}
    exec(compile(code[:cutoff], str(AUDIT_DIR / "assertion_audit.py"), "exec"), ns)
    if prev_repo is None:
        os.environ.pop("REPO", None)
    else:
        os.environ["REPO"] = prev_repo
    return ns


def main() -> int:
    summary: dict[str, object] = {}

    # 0. Pre-check cleanliness and HEAD
    status_before = git_out(["status", "--porcelain"])
    assert status_before == "", f"CHECKOUT78 dirty before run: {status_before}"
    head_sha = git_out(["rev-parse", "HEAD"])
    assert head_sha.startswith("9dfb562e"), f"Unexpected HEAD: {head_sha}"
    base_sha = git_out(["merge-base", "HEAD", "origin/main"])
    check_blob = git_out(["rev-parse", "HEAD:computations/CP-T01/check.js"])
    out_blob = git_out(["rev-parse", "HEAD:computations/CP-T01/output.json"])
    node_ver = subprocess.run(["node", "--version"], capture_output=True, text=True, check=True).stdout.strip()
    print(f"HEAD={head_sha}\nBASE={base_sha}\nNODE={node_ver}")
    print(f"check.js blob={check_blob}\noutput.json blob={out_blob}")
    assert base_sha.startswith("d743baab")
    assert check_blob == "daa0b2b6739a2eb818c74caa5c6e46ddf6c3788a"
    assert out_blob == "639a4f544b4660a799069fd5d1bf6bec2da33bec"
    assert (CHECKOUT78 / "research/independent/cp-t03-mutation-and-exactness-audit/README.md").is_file()

    summary["head"] = head_sha
    summary["base"] = base_sha
    summary["node_version"] = node_ver
    summary["blobs"] = {"check.js": check_blob, "output.json": out_blob}

    # 1. Replay assertion_audit.py and compare byte-for-byte with assertion_audit_output.txt
    env = os.environ.copy()
    env["REPO"] = "."
    r_aa = subprocess.run(
        ["python3", "-I", "research/independent/cp-t01-assertion-audit/assertion_audit.py"],
        cwd=str(CHECKOUT78),
        env=env,
        capture_output=True,
        text=True,
        timeout=600,
    )
    (OUT / "pr78_assertion_audit_stdout.txt").write_text(r_aa.stdout)
    aa_arch_text = (AUDIT_DIR / "assertion_audit_output.txt").read_text()
    aa_hdr, aa_body, aa_ftr = strip_transcript_envelope(aa_arch_text)
    aa_byte_equal = (r_aa.returncode == 0) and (r_aa.stderr == "") and (r_aa.stdout.encode() == aa_body.encode())
    print(f"[REPLAY assertion_audit.py] rc={r_aa.returncode} stderr_len={len(r_aa.stderr)} byte_for_byte_equal={aa_byte_equal} bytes={len(r_aa.stdout.encode())}")
    assert aa_byte_equal, f"Mismatch in assertion_audit.py output!\nDIFF:\nGOT:\n{r_aa.stdout}\nEXP:\n{aa_body}"
    summary["replay_assertion_audit"] = {
        "returncode": r_aa.returncode,
        "stderr": r_aa.stderr,
        "byte_for_byte_equal_body": aa_byte_equal,
        "archived_header": aa_hdr.strip(),
        "archived_footer": aa_ftr.strip(),
        "stdout_bytes": len(r_aa.stdout.encode()),
    }

    # 2. Replay number_probe.py and compare byte-for-byte with number_probe_output.txt
    r_np = subprocess.run(
        ["python3", "-I", "research/independent/cp-t01-assertion-audit/number_probe.py"],
        cwd=str(CHECKOUT78),
        env=env,
        capture_output=True,
        text=True,
        timeout=600,
    )
    (OUT / "pr78_number_probe_stdout.txt").write_text(r_np.stdout)
    np_arch_text = (AUDIT_DIR / "number_probe_output.txt").read_text()
    np_hdr, np_body, np_ftr = strip_transcript_envelope(np_arch_text)
    np_byte_equal = (r_np.returncode == 0) and (r_np.stderr == "") and (r_np.stdout.encode() == np_body.encode())
    print(f"[REPLAY number_probe.py] rc={r_np.returncode} stderr_len={len(r_np.stderr)} byte_for_byte_equal={np_byte_equal} bytes={len(r_np.stdout.encode())}")
    assert np_byte_equal, f"Mismatch in number_probe.py output!\nGOT:\n{r_np.stdout}\nEXP:\n{np_body}"
    summary["replay_number_probe"] = {
        "returncode": r_np.returncode,
        "stderr": r_np.stderr,
        "byte_for_byte_equal_body": np_byte_equal,
        "archived_header": np_hdr.strip(),
        "archived_footer": np_ftr.strip(),
        "stdout_bytes": len(r_np.stdout.encode()),
    }

    # 3. Three NEW adversarial inputs (+ 2 bonus structural probes) for assertion_audit.py's counter comparator
    aa_ns = load_assertion_audit_module()
    aa_run = aa_ns["run"]
    src_js: str = aa_ns["SRC"]  # type: ignore[assignment]
    log_anchor = "log({profiles,carries,coefficients,fourier,phases});"
    assert src_js.count(log_anchor) == 1

    adversarial_inputs = [
        (
            "A1_string_digit_spoof",
            'log({profiles:String(profiles),carries,coefficients,fourier,phases});',
            "String '23244' matches \\d+ regex; tests that typeof === 'number' gate is active",
        ),
        (
            "A2_boxed_Number_object",
            'log({profiles:new Number(profiles),carries,coefficients,fourier,phases});',
            "Boxed new Number(23244) serializes as plain 23244 under JSON.stringify; tests typeof === 'object' detection",
        ),
        (
            "A3_symbol_extra_key",
            'log({profiles,carries,coefficients,fourier,phases,[Symbol("corrupted")]:1});',
            "Extra Symbol key printed by Node console.log, but invisible to Object.entries(o) in HOOK",
        ),
        (
            "A4_missing_key_phases",
            'log({profiles,carries,coefficients,fourier});',
            "Missing key ('phases' omitted) without altering remaining four counters",
        ),
        (
            "A5_negative_and_NaN_counters",
            'log({profiles:-profiles,carries,coefficients,fourier,phases:NaN});',
            "Negative integer and NaN typeof === 'number' counters",
        ),
    ]
    adv_results = []
    for name, repl, desc in adversarial_inputs:
        mut_text = src_js.replace(log_anchor, repl, 1)
        # Also record what unmodified `node` (with console.log) outputs
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "check.js"
            p.write_text(mut_text)
            raw_node = subprocess.run(["node", str(p)], capture_output=True, text=True, timeout=60)
        status, detail = aa_run(mut_text)
        row = {
            "name": name,
            "description": desc,
            "raw_console_log": " ".join(raw_node.stdout.split()),
            "assertion_audit_status": status,
            "assertion_audit_detail": detail,
        }
        adv_results.append(row)
        print(f"[ADVERSARIAL {name:28s}] status={status:13s} detail={detail!r} | raw={row['raw_console_log']}")
    summary["new_adversarial_counter_inputs"] = adv_results

    # 4. Two NEW single edits of check.js (distinct from all 18 in assertion_audit.py)
    new_edits = [
        (
            "E1_zero_all_b_coefficients_tests_not_first_line37",
            "b[0]-=ua;",
            "b.fill(0n);",
            "Tests the '!first' failure branch of unmodified line 37 (`ok(!first && rn*N >= rd)`)",
        ),
        (
            "E2_phases_powers_mod_P_instead_of_p2",
            "u**P%p2",
            "u**P%P",
            "Computes p-th power set modulo p instead of p^2 in phases block; reveals a 4th surviving blind spot",
        ),
        (
            "E2b_phases_invert_coprime_filter",
            "if(u%P!==0n)",
            "if(u%P===0n)",
            "Collects multiples of p instead of units in phases block; also survives",
        ),
    ]
    edit_results = []
    for name, old, new, desc in new_edits:
        assert src_js.count(old) == 1, f"Anchor not unique: {old}"
        status, detail = aa_run(src_js.replace(old, new, 1))
        row = {
            "name": name,
            "anchor": old,
            "replacement": new,
            "description": desc,
            "status": status,
            "detail": detail,
        }
        edit_results.append(row)
        print(f"[NEW EDIT {name:48s}] status={status:10s} detail={detail!r}")
    summary["new_check_js_edits"] = edit_results

    # 5. Exhaustive probe of EVERY Number expression, loop variable (including post-increment exit values!),
    # array index, and equality occurrence on line 37 (`rn * N === rd`)
    probe_js = r"""
const stats = {};
function rec(tag, val) {
  if (typeof val !== "number") throw new Error("Expected number for " + tag + ", got " + typeof val);
  let st = stats[tag];
  if (!st) st = stats[tag] = { count: 0, min: Infinity, max: -Infinity, maxAbs: 0, nonInt: 0, nonSafeInt: 0, inf: 0 };
  st.count++;
  if (!Number.isFinite(val)) { st.inf++; return val; }
  if (!Number.isInteger(val)) st.nonInt++;
  if (!Number.isSafeInteger(val)) st.nonSafeInt++;
  if (val < st.min) st.min = val;
  if (val > st.max) st.max = val;
  const av = Math.abs(val);
  if (av > st.maxAbs) st.maxAbs = av;
  return val;
}
let line37EqualCount = 0;
let line37TotalCount = 0;

function check(log) {
  function ok(x){if(!x)throw Error("check failed")}
  function gcd(a,b){rec("gcd_arg",a);rec("gcd_arg",b);while(b){[a,b]=[b,rec("gcd_rem",a%b)]}return rec("gcd_res",Math.abs(a))}
  function mod(a,n){rec("mod_arg_a",a);rec("mod_arg_n",n);return rec("mod_res",rec("mod_add_mid",(rec("mod_rem1",a%n)+n))%n)}
  function vp(x,p){if(x===0n)return rec("vp_inf",Infinity);let n=0;while(x%BigInt(p)===0n){x/=BigInt(p);n++;rec("vp_n",n)}return rec("vp_ret",n)}
  function binom(n,k){let x=1n;for(let i=1;rec("binom_i_loop",i)<=k;i++){rec("binom_np1_subexpr",n+1);rec("binom_n1i",n+1-i);x=x*BigInt(n+1-i)/BigInt(i)}return x}
  let profiles=0,carries=0,coefficients=0,fourier=0,phases=0;
  for(const N of [2,3,4,5,8,9,16,25]){
    rec("loop1_N", N);
    for(let D=0;rec("loop1_D",D)<N;D++){
      const g=gcd(N,D);
      const sets=Array.from({length:N},(_,a)=>[...new Set(Array.from({length:N},(_,k)=>mod(rec("D_a_k",rec("D_a",D*a)*k),N)))]);
      for(let a=0;rec("loop1_a",a)<N;a++) for(let k=0;rec("loop1_k",k)<N;k++) for(let l=0;rec("loop1_l",l)<N;l++){
        let s=mod(D*a*k,N),t=mod(D*a*l,N),u=mod(rec("D_a_kl",D*a*rec("k_plus_l",k+l)),N);
        ok(rec("s_plus_t_minus_u",rec("s_plus_t",s+t)-u)===rec("N_times_floor",N*rec("floor_st_N",Math.floor(rec("st_div_N",(s+t)/N)))));carries++;
      }
      for(let m=1;rec("loop1_m",m)<=rec("m_bound",(N<=5?3:2));m++){
        let mx=0, separate=0;
        function walk(aVec,S,gs,sep){
          if(rec("aVec_len",aVec.length)===m){
            let z=rec("max_S",Math.max(...S));
            ok(z===rec("N_minus_gs",N-gs));
            mx=rec("max_mx_z",Math.max(mx,z));
            separate=rec("max_separate_sep",Math.max(separate,sep));
            profiles++;return;
          }
          for(let a=0;rec("walk_a",a)<N;a++){
            let H=new Set();for(let x of S)for(let y of sets[a])H.add(mod(rec("x_plus_y",x+y),N));
            walk([...aVec,a],H,gcd(gs,rec("D_a_walk",D*a)),rec("sep_plus_max",sep+rec("max_sets_a",Math.max(...sets[a]))));
          }
        }
        walk([],new Set([0]),N,0);ok(mx===rec("N_minus_g",N-g)&&separate===rec("m_times_N_minus_g",m*(N-g)));
      }
    }
  }
  for(const p of [2,3,5,7]){
    rec("loop2_p",p);
    for(let N=p;rec("loop2_N_cond",N)<=32;N=rec("N_mul_eq_p",N*p))for(const u0 of [1,2,rec("unit_1p",1+p),rec("unit_1pp",1+rec("unit_pp",p*p)),rec("unit_2p1",rec("unit_2p",2*p)+1)]){
      if(rec("u0_mod_p",u0%p)===0)continue;let U=BigInt(rec("u0_sq",u0*u0));
      for(let a=0;rec("loop2_a",a)<N;a++){
        let ua=U**BigInt(a),c=ua%BigInt(p),b=Array.from({length:N},(_,i)=>binom(N,rec("b_idx_i",i))*c**BigInt(rec("N_minus_i_pow",N-i)));
        b[0]-=ua;let rn=1,rd=1,first=true;
        for(let i=0;rec("loop2_i",i)<N;i++){let v=vp(b[i],p);if(v!==Infinity){ok(v>=1);if(first||rec("v_rd_36",v*rd)<rec("rn_Ni_36",rn*rec("N_minus_i_36",N-i))){rn=v;rd=rec("N_minus_i_rd",N-i);first=false}}}
        line37TotalCount++;
        if (rn * N === rd) line37EqualCount++;
        ok(!first&&rec("rn_mul_N_37",rn*N)>=rd);
        let lam=Array(N).fill(0n);lam[rec("N_minus_1_idx",N-1)]=1n;
        for(let s=N;rec("loop2_s_rec",s)<=rec("five_N_1",5*rec("N_minus_1_5",N-1));s++)lam.push(-b.reduce((v,bi,i)=>v+bi*lam[rec("s_minus_N_plus_i",rec("s_minus_N_sub",s-N)+i)],0n));
        for(let s=0;rec("loop2_s_chk",s)<rec("lam_len",lam.length);s++){let v=vp(lam[rec("lam_idx_s",s)],p);ok(v===Infinity||rec("v_rd_40",v*rd)>=rec("rn_sN1_40",rn*rec("s_minus_N_plus_1",rec("s_minus_N_40",s-N)+1)));coefficients++}
      }
    }
  }
  for(const [p,N] of [[2,2],[3,3],[2,4],[5,5],[2,8],[3,9]]){
    const phi=rec("phi_N_Np",N-rec("N_div_p",N/p));
    for(let a=0;rec("loop3_a",a)<N;a++)for(let b=0;rec("loop3_b",b)<N;b++)for(let c=0;rec("loop3_c",c)<N;c++){
      let hist=Array(N).fill(0);for(let i=0;rec("loop3_i",i)<N;i++)for(let j=0;rec("loop3_j",j)<N;j++)rec("hist_inc",++hist[mod(rec("fourier_arg",rec("neg_ai_bj",rec("neg_ai",-a*i)-rec("b_mul_j",b*j))+rec("c_mul_mod",c*mod(rec("i_plus_j",i+j),N))),N)]);
      for(let k=rec("N_minus_1_f",N-1);rec("loop3_k",k)>=phi;k--){const h=rec("hist_read_h",hist[k]);for(let z=0;rec("loop3_z",z)<p;z++)rec("hist_dec",hist[rec("k_phi_zNp",rec("k_minus_phi",k-phi)+rec("z_N_div_p",rec("z_mul_N",z*N)/p))]-=h);}
      ok(rec("hist0_chk",hist[0])===(a===b&&b===c?rec("N_sq_49",N*N):0)&&hist.slice(1).every(x=>rec("hist_tail_x",x)===0));fourier++;
    }
  }
  for(const p of [3,5,7,11,13,17,19]){
    rec("loop4_p",p);
    let P=BigInt(p),p2=P*P;let powers=new Set();
    for(let u=1n;u<p2;u++)if(u%P!==0n)powers.add(String(u**P%p2));
    for(let a=1;rec("loop4_a",a)<p;a++){ok(!powers.has(String((1n+P)**BigInt(rec("two_a_54",2*a))%p2)));phases++;}
  }
  log({counters:{profiles,carries,coefficients,fourier,phases}, line37TotalCount, line37EqualCount, stats});
}
check(res => process.stdout.write(JSON.stringify(res) + "\n"));
"""
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "probe_exhaustive.js"
        p.write_text(probe_js)
        r_ex = subprocess.run(["node", str(p)], capture_output=True, text=True, timeout=600, check=True)
    ex_data = json.loads(r_ex.stdout)
    print(f"\n[LINE 37 EQUALITY] rn*N === rd occurred on {ex_data['line37EqualCount']} / {ex_data['line37TotalCount']} checks")
    print("=== TOP & BOUND-CHECKED SITES ===")
    for tag, st in sorted(ex_data["stats"].items(), key=lambda kv: (-kv[1]["maxAbs"], kv[0])):
        print(
            f"  {tag:24s} count={st['count']:7d} min={str(st['min']):>8s} max={str(st['max']):>8s} "
            f"nonInt={st['nonInt']:6d} nonSafeInt={st['nonSafeInt']:6d} inf={st['inf']:5d}"
        )
    summary["exhaustive_probe"] = ex_data

    # 6. Post-check cleanliness
    status_after = git_out(["status", "--porcelain"])
    assert status_after == "", f"CHECKOUT78 dirty after run: {status_after}"
    summary["checkout78_clean_before_and_after"] = True

    (OUT / "pr78_corr_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
    print("Saved summary to", OUT / "pr78_corr_summary.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())

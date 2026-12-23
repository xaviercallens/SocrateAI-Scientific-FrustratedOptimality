"""Number (binary64) exactness probe for computations/CP-T01/check.js, on a temporary copy.
Instrumented: every argument and result of mod and gcd (this covers the inline products D*a*k, D*a*(k+l), x+y, D*a and
-a*i-b*j+c*mod(i+j,N), which are only ever passed to them), the two valuation products of the Newton-slope tests
(v*rd, rn*(N-i), rn*(s-N+1)), u0*u0 and the histogram entries. Not instrumented, bounded by inspection in the README:
s+t-u, N*Math.floor((s+t)/N), sep+max, m*(N-g), N-N/p, k-phi+z*N/p, 2*a. Everything else in the file is BigInt.
Usage: REPO=<repository root> python3 -I number_probe.py"""
import os, pathlib, subprocess, tempfile
REPO = pathlib.Path(os.environ.get("REPO", ".")); S = (REPO / "computations/CP-T01/check.js").read_text()
EDITS = [
 ('  function ok(x){if(!x)throw Error("check failed")}',
  '  let MAXABS=0;function seen(v){if(typeof v==="number"&&v!==Infinity){if(!Number.isSafeInteger(v))throw Error("NON-EXACT "+v);if(Math.abs(v)>MAXABS)MAXABS=Math.abs(v)}return v}\n  function ok(x){if(!x)throw Error("check failed")}'),
 ('function gcd(a,b){while(b){[a,b]=[b,a%b]}return Math.abs(a)}', 'function gcd(a,b){seen(a);seen(b);while(b){[a,b]=[b,a%b]}return seen(Math.abs(a))}'),
 ('function mod(a,n){return ((a%n)+n)%n}', 'function mod(a,n){seen(a);seen(n);return seen(((a%n)+n)%n)}'),
 ('let U=BigInt(u0*u0);', 'let U=BigInt(seen(u0*u0));'),
 ('if(first||v*rd<rn*(N-i))', 'if(first||seen(v*rd)<seen(rn*(N-i)))'),
 ('ok(v===Infinity||v*rd>=rn*(s-N+1))', 'ok(v===Infinity||seen(v*rd)>=seen(rn*(s-N+1)))'),
 ('hist[k-phi+z*N/p]-=h;', 'hist[seen(k-phi+z*N/p)]-=h;seen(h);'),
 ('  log({profiles,carries,coefficients,fourier,phases});', '  console.error("MAXABS="+MAXABS+" MAX_SAFE_INTEGER="+Number.MAX_SAFE_INTEGER);\n  log({profiles,carries,coefficients,fourier,phases});'),
]
for o, n in EDITS:
    assert S.count(o) == 1, "anchor not unique: " + o[:40]; S = S.replace(o, n)
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "check.js"); open(p, "w").write(S)
    r = subprocess.run(["node", p], capture_output=True, text=True, timeout=600)
print("exit code:", r.returncode); print(r.stderr.strip()[:300]); print("counters:", " ".join(r.stdout.split()))

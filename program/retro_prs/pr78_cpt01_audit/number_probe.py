"""Number (binary64) exactness probe for computations/CP-T01/check.js, on a temporary copy.

seen(v) throws if v is a Number that is not a safe integer and records the largest magnitude. It wraps:
  - every argument and result of mod and gcd (this covers the inline products D*a*k, D*a*(k+l), x+y, D*a and
    -a*i-b*j+c*mod(i+j,N), which are only ever passed to them);
  - the carry line 15: s+t, s+t-u and N*Math.floor((s+t)/N);
  - the profile lines 23 and 26: sep+Math.max(...) and m*(N-g);
  - the slope lines 36, 37 and 40: v*rd, rn*(N-i), rn*N, rn*(s-N+1); and u0*u0, 5*(N-1);
  - the Fourier block: phi = N-N/p, the index k-phi+z*N/p, every value written to hist (++ and -=), N*N;
  - 2*a at line 55.
quo(x, n) replaces (s+t)/N at line 15: this quotient is NOT an integer in general. It counts the non-integral quotients and
throws unless Math.floor of the binary64 quotient equals the exact integer quotient computed with BigInt.
The five logged counters are checked to be safe integers and reported apart (they are counts, larger than any operand).
Not wrapped, read in the code: see "Not instrumented" in the README.
Usage: REPO=<repository root> python3 -I number_probe.py"""
import os, pathlib, subprocess, sys, tempfile
REPO = pathlib.Path(os.environ.get("REPO", ".")); S = (REPO / "computations/CP-T01/check.js").read_text()
EDITS = [
 ('  function ok(x){if(!x)throw Error("check failed")}',
  '  let MAXABS=0,QN=0,QFRAC=0;function seen(v){if(typeof v!=="number")throw Error("NOT A NUMBER "+typeof v);if(!Number.isSafeInteger(v))throw Error("NON-EXACT "+v);if(Math.abs(v)>MAXABS)MAXABS=Math.abs(v);return v}\n'
  '  function quo(x,n){const q=x/n;QN++;if(!Number.isInteger(q))QFRAC++;if(BigInt(Math.floor(q))!==BigInt(x)/BigInt(n))throw Error("FLOOR MISMATCH "+x+"/"+n);return q}\n'
  '  function ok(x){if(!x)throw Error("check failed")}'),
 ('function gcd(a,b){while(b){[a,b]=[b,a%b]}return Math.abs(a)}', 'function gcd(a,b){seen(a);seen(b);while(b){[a,b]=[b,a%b]}return seen(Math.abs(a))}'),
 ('function mod(a,n){return ((a%n)+n)%n}', 'function mod(a,n){seen(a);seen(n);return seen(((a%n)+n)%n)}'),
 ('ok(s+t-u===N*Math.floor((s+t)/N));', 'ok(seen(seen(s+t)-u)===seen(N*Math.floor(quo(s+t,N))));'),
 ('sep+Math.max(...sets[a])', 'seen(sep+Math.max(...sets[a]))'),
 ('separate===m*(N-g)', 'separate===seen(m*(N-g))'),
 ('let U=BigInt(u0*u0);', 'let U=BigInt(seen(u0*u0));'),
 ('if(first||v*rd<rn*(N-i))', 'if(first||seen(v*rd)<seen(rn*(N-i)))'),
 ('ok(!first&&rn*N>=rd);', 'ok(!first&&seen(rn*N)>=rd);'),
 ('s<=5*(N-1);', 's<=seen(5*(N-1));'),
 ('ok(v===Infinity||v*rd>=rn*(s-N+1))', 'ok(v===Infinity||seen(v*rd)>=seen(rn*(s-N+1)))'),
 ('const phi=N-N/p;', 'const phi=seen(N-seen(N/p));'),
 ('hist[mod(-a*i-b*j+c*mod(i+j,N),N)]++;', 'seen(++hist[mod(-a*i-b*j+c*mod(i+j,N),N)]);'),
 ('hist[k-phi+z*N/p]-=h;', 'seen(hist[seen(k-phi+seen(z*N/p))]-=seen(h));'),
 ('(a===b&&b===c?N*N:0)', '(a===b&&b===c?seen(N*N):0)'),
 ('BigInt(2*a)%p2', 'BigInt(seen(2*a))%p2'),
 ('  log({profiles,carries,coefficients,fourier,phases});',
  '  for(const c of [profiles,carries,coefficients,fourier,phases])if(!Number.isSafeInteger(c))throw Error("COUNTER NON-EXACT "+c);\n'
  '  console.error("MAXABS="+MAXABS+" MAX_SAFE_INTEGER="+Number.MAX_SAFE_INTEGER);\n'
  '  console.error("quotients (s+t)/N: "+QN+" evaluated, "+QFRAC+" not integers, floor equal to the exact quotient on all");\n'
  '  console.error("largest counter: "+Math.max(profiles,carries,coefficients,fourier,phases));\n'
  '  log({profiles,carries,coefficients,fourier,phases});'),
]
for o, n in EDITS:
    assert S.count(o) == 1, "anchor not unique: " + o[:40]; S = S.replace(o, n)
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "check.js"); open(p, "w").write(S)
    r = subprocess.run(["node", p], capture_output=True, text=True, timeout=600)
print("exit code:", r.returncode); print(r.stderr.strip()[:600]); print("counters:", " ".join(r.stdout.split()))
sys.exit(0 if r.returncode == 0 and "MAXABS=" in r.stderr else 1)

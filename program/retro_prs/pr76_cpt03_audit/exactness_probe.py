"""Float64 exactness probe for computations/CP-T03/check.js (read-only on the repository file).
The checker mixes BigInt sections with plain JavaScript `Number` (IEEE 754 binary64) sections. Integer arithmetic in
binary64 is exact only while every value is a safe integer, i.e. |v| <= 2^53 - 1. This probe instruments the three
Number helpers (`mod`, `add`, `scale`) in a temporary copy, raises if any value passing through them is not a safe
integer, and prints the largest magnitude seen. It changes no repository file. Run: python3 -I exactness_probe.py"""
import pathlib, subprocess, tempfile, os
UP = pathlib.Path(os.environ.get("REPO", "."))
SRC = (UP / "computations/CP-T03/check.js").read_text()
old = '  const ok=(x,m)=>{if(!x)throw Error(m||"check")};\n  const mod=(a,n)=>((a%n)+n)%n;'
new = ('  let MAXABS=0; const seen=v=>{if(typeof v==="number"){const w=Math.abs(v); if(w>MAXABS)MAXABS=w;\n'
       '    if(!Number.isSafeInteger(v))throw Error("NON-EXACT float64 value: "+v);} return v;};\n'
       '  const ok=(x,m)=>{if(!x)throw Error(m||"check")};\n'
       '  const mod=(a,n)=>{seen(a);seen(n);return seen(((a%n)+n)%n)};')
old2 = '  const add=(...vs)=>vs[0].map((x,i)=>vs.reduce((s,v)=>s+v[i],0));\n  const scale=(x,a)=>x.map(v=>v*a);'
new2 = ('  const add=(...vs)=>vs[0].map((x,i)=>seen(vs.reduce((s,v)=>s+seen(v[i]),0)));\n'
        '  const scale=(x,a)=>x.map(v=>seen(seen(v)*seen(a)));')
old3 = '  return {relation,'
for o in (old, old2, old3):
    assert SRC.count(o) == 1, "anchor not unique: " + o[:40]
S = SRC.replace(old, new).replace(old2, new2).replace(old3,
    '  console.error("MAXABS="+MAXABS+"  MAX_SAFE_INTEGER="+Number.MAX_SAFE_INTEGER);\n  return {relation,')
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
    f.write(S); p = f.name
try:
    r = subprocess.run(["node", p], capture_output=True, text=True, timeout=900)
finally:
    os.unlink(p)
print("exit code:", r.returncode)
print(r.stderr.strip())
print("counters:", r.stdout.strip())

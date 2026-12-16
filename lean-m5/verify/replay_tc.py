import sys, subprocess, time; sys.path.insert(0,'/mnt/data/xdev-cache/lean-m5/verify/tools')
import vrun
tc=open(vrun.V+'/tools/closure.txt').read().split(); ok=0; bad=[]; t0=time.time()
for m in tc:
    r=subprocess.run(vrun.sandbox([vrun.BIN+'/leanchecker','-v',m],vrun.V),capture_output=True,text=True)
    if r.returncode==0: ok+=1
    else: bad.append(m); print('FAIL',m,r.returncode,(r.stdout+r.stderr)[-800:],flush=True)
    print(f'{ok}/{len(tc)} ok, {len(bad)} failed, {time.time()-t0:.0f}s {m}',flush=True)
print('REPLAY DONE ok',ok,'bad',bad)

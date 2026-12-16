import sys, subprocess, time; sys.path.insert(0,'/mnt/data/xdev-cache/lean-m5/verify/tools')
import vrun
for m in sys.argv[1:]:
    t=time.time()
    r=subprocess.run(vrun.sandbox([vrun.BIN+'/leanchecker','-v',m],vrun.V),capture_output=True,text=True)
    print(f'=== {m}: rc={r.returncode} {time.time()-t:.0f}s',flush=True); print((r.stdout+r.stderr)[-800:],flush=True)

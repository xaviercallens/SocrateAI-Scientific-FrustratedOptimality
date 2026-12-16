import sys, subprocess, time; sys.path.insert(0,'/mnt/data/xdev-cache/lean-m5/verify/tools')
import vrun
t=time.time(); r=subprocess.run(vrun.sandbox([vrun.BIN+'/leanchecker','-v','--fresh',sys.argv[1]],vrun.V),capture_output=True,text=True)
print(sys.argv[1],'rc',r.returncode,f'{time.time()-t:.0f}s',(r.stdout+r.stderr)[-1500:],flush=True)

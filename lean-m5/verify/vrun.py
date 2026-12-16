#!/usr/bin/env python3
"""Verifier runner. `lean` on single files of verify/tree inside bwrap: no network, no home, only verify/ writable."""
import os, sys, time, subprocess, glob
M='/mnt/data/xdev-cache/lean-m5'; V=M+'/verify'; P=M+'/TauCeti'; ELAN='/mnt/data/home/xavkal/.elan'
BIN=ELAN+'/toolchains/leanprover--lean4---v4.36.0/bin'
LP=':'.join([V+'/out',P+'/.lake/build/lib/lean']+sorted(glob.glob(P+'/.lake/packages/*/.lake/build/lib/lean')))
def sandbox(cmd,cwd):
    return ['nice','-n','19','ionice','-c3','taskset','-c','2,3','bwrap','--die-with-parent','--unshare-net','--unshare-pid','--clearenv',
      '--ro-bind','/usr','/usr','--ro-bind','/bin','/bin','--ro-bind','/lib','/lib','--ro-bind','/lib64','/lib64','--ro-bind','/etc','/etc',
      '--proc','/proc','--dev','/dev','--tmpfs','/tmp','--ro-bind',ELAN,ELAN,'--ro-bind',M,M,'--bind',V,V,
      '--setenv','PATH',BIN+':/usr/bin:/bin','--setenv','HOME','/tmp','--setenv','ELAN_HOME',ELAN,
      '--setenv','LEAN_PATH',LP,'--chdir',cwd]+cmd
def compile(srcroot,mod):
    f=mod.replace('.','/'); os.makedirs(os.path.dirname(V+'/out/'+f),exist_ok=True)
    t=time.time()
    r=subprocess.run(sandbox([BIN+'/lean','-DautoImplicit=false','-j2','-R',srcroot,'-o',V+'/out/'+f+'.olean',srcroot+'/'+f+'.lean'],srcroot),capture_output=True,text=True)
    print(f'=== {mod}: rc={r.returncode} {time.time()-t:.0f}s',flush=True); print(r.stdout+r.stderr,flush=True)
    return r.returncode
T=V+'/tree'
ROOTS={'LeechCoeff':T+'/lean','LeechEncl':T+'/lean','LeechZeta':T+'/lean'}
ORDER=['LeechCoeff','LeechEncl','LeechTau','LeechZeta','LeechEM','LeechHecke','LeechZeroExist','LeechZero1']
if __name__=='__main__':
    if sys.argv[1]=='build':
        for n in ORDER:
            if compile(ROOTS.get(n,T+'/lean-m5/compat'),'FrustratedOptimality.'+n): sys.exit(1)
        for n in ['Bridge','BridgeZero','Audit']:
            if compile(T+'/lean-m5','LeechM5.'+n): sys.exit(1)
        print('BUILD DONE')
    elif sys.argv[1]=='sh':
        sys.exit(subprocess.run(sandbox(sys.argv[2:],V)).returncode)

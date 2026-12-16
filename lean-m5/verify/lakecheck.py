import sys, subprocess; sys.path.insert(0,'/mnt/data/xdev-cache/lean-m5/verify/tools')
import vrun
cmd=vrun.sandbox([vrun.BIN+'/lake','build','--no-build','--no-cache','TauCeti.NumberTheory.ModularForms.ThetaSeries.Leech'],vrun.M+'/TauCeti')
r=subprocess.run(cmd,capture_output=True,text=True); print('rc',r.returncode); print((r.stdout+r.stderr)[-1500:])

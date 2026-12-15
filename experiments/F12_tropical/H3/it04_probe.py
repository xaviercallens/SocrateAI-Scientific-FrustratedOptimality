import sys, os, time, faulthandler; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
faulthandler.dump_traceback_later(8, exit=True)
from h3lib import *
import arbtheta as T
v = arb("1.000001"); w = v.root(3)**2
print(w.str(20), flush=True)
t=time.time(); x = T.theta_m1(16*w, *LAT["FCC"]); print(x.str(10), time.time()-t, flush=True)
t=time.time(); x = T.theta_m1(16/w, *LAT["FCC"]); print(x.str(10), time.time()-t, flush=True)

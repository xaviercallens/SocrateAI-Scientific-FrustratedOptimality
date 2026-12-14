import time,sys,os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
t=time.time()
import common_f8 as C
from flint import arb
print("import",time.time()-t); t=time.time()
print((-C.G_real(arb("12.8")).log()).str(30)); print("eval",time.time()-t)

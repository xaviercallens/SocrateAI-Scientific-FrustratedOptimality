import numpy as np, time
from narain import *
rng=np.random.default_rng(0)
for c in (2,3):
    w=0; t=time.time()
    for i in range(20):
        p=rng.normal(0,0.4,c*c); a=f_and_grad(p,c,1.0); b=f_and_grad_red(p,c,1.0)
        if a[0]<1e5: w=max(w,abs(a[0]-b[0])/a[0],np.abs(a[1]-b[1]).max()/a[0])
    print(c,'max rel diff raw vs reduced',w,time.time()-t)

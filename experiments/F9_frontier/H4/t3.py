import numpy as np, time
from narain import *
rng=np.random.default_rng(0)
p0=pack(*lambda_point(cartan_A(3)))
for tol in (1e-17,1e-11):
    for b in (1.0,2.0,4.0):
        t=time.process_time(); n=0
        for i in range(6):
            p=p0+rng.normal(0,0.3,9); f,g=f_and_grad_red(p,3,b,tol=tol); n+=1
        print(tol,b,'cpu s/eval',(time.process_time()-t)/n, f)

import sys; sys.path.insert(0,'/home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F22c_crystals_why/verify_cert')
from v_mp import *
mp.mp.dps=40
for k,c0 in (('cscl',mp.mpc('1.85488414074901','45.3097119638443')),('zns',mp.mpc('1.76173161316177','12.3044394673752'))):
    for t0 in (0.6,1):
        z=mp.findroot(lambda s: Z(k,s,t0), c0, tol=1e-22, maxsteps=10)
        print(k,'t0',t0,'zero',mp.nstr(z.real,22),mp.nstr(z.imag,22),flush=True)
# Z3 at sigma: Epstein via Mellin split (own), vs producer's M
def Z3(s,t0=mp.mpf(1)):
    f1=lambda t: t**(s-1)*(mp.jtheta(3,0,mp.exp(-mp.pi*t))**3-1)
    f2=lambda t: t**(-s-1)*t**1.5*mp.jtheta(3,0,mp.exp(-mp.pi*t))**3 - 0
    # Lambda = int_1^inf[t^{s-1}(T-1)+t^{-s-1}T(1/t)] - 1/s - 1/(3/2-s)
    I=mp.quad(f1,[1,3,10,60,400])+mp.quad(lambda t: t**(-s-1)*t**1.5*mp.jtheta(3,0,mp.exp(-mp.pi*t))**3,[1,3,10,60,400])
    return mp.pi**s*(I-1/s-1/(mp.mpf(1.5)-s))/mp.gamma(s)
for sg in ('1.5617316131617681','1.6548841407490118'):
    sg=mp.mpf(sg); print('Z3(',sg,')=',mp.nstr(Z3(sg),10))
print('Z3 brute check at s=3', mp.nstr(Z3(mp.mpf(3)),12), 'direct', mp.nstr(sum(mp.mpf(1)/(x*x+y*y+z*z)**3 for x in range(-25,26) for y in range(-25,26) for z in range(-25,26) if x*x+y*y+z*z),12))

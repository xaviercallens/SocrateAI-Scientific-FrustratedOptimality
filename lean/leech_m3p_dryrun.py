# lean/leech_m3p_dryrun.py — dry run and parameter choice for M3' (51 zeros, disk form).
# Run from the repo root: /mnt/data/xdev-cache/venv-arb/bin/python3 -I lean/leech_m3p_dryrun.py 750
# Refines each zero of zeros_1000.json by Newton (Arb, 300 bits), fixes the Lean parameters
# (Dd, M, h, r, N, Nt) and checks the Lean certificate in the exact emulation leech_m3p_emu.py.
import sys, json, math, time, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from leech_m3p_emu import *
from flint import acb, arb, ctx
from fractions import Fraction as Fr
ctx.prec=300
Z0=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../experiments/F1_leech_zeros/zeros_1000.json')))
KK=arb(65520)/691
def Zf(s):
    return KK*(s.zeta()*(s-11).zeta()-sum((TAU[n]*acb(n)**(-s) for n in range(1,400)),acb(0)))
NMAX=int(sys.argv[1]) if len(sys.argv)>1 else 1500
ONLY=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else None
STEPS=make_steps(NMAX)
DEXP=18; D=10**DEXP
def divisor_at_least(x):
    # smallest divisor of 10^DEXP that is >= x
    best=None
    for i in range(DEXP+1):
        for j in range(DEXP+1):
            v=2**i*5**j
            if v>=x and (best is None or v<best): best=v
    return best
def M_of(Dd): return 259*(1+Dd)*Dd*Dd
def try_cert(A,B,Dd,Hd,N,Nt):
    q=D//Hd; a0=A-11*D; a1=a0+q
    Mw=(max(abs(a0),abs(a1))+abs(B))//D+1; Ms=(abs(A+q)+abs(B))//D+1
    st=STEPS[:N]
    l0=powsGo(P,30,a0,B,D,st); l1=powsGo(P,30,a1,B,D,st)
    B0=zBallN(P,N,Nt,Ms,Mw,a0,B,D,lambda n:l0[n-1])
    B1=zBallN(P,N,Nt,Ms,Mw,a1,B,D,lambda n:l1[n-1])
    S=slopeBallG(Hd,B0,B1)
    Ed=(1<<P)//(abs(B0[0])+abs(B0[1])+B0[2])
    etad=10**15; etan=-(-S[2]*etad//(1<<P))
    alphad=10**9
    mod2=S[0]**2+S[1]**2
    alphan=math.isqrt(mod2*alphad**2)//(1<<P)
    while (alphan*(1<<P))**2>mod2*alphad**2: alphan-=1
    M=M_of(Dd)
    eta=Fr(M,Hd)+Fr(etan,etad); alpha=Fr(alphan,alphad)
    if alpha<=eta: return None
    r=(alpha-eta)/(2*M); Rd=math.ceil(1/r)
    ok=Fr(1,Ed) < (alpha-(Fr(M,Rd)+eta))/Rd
    g=Fr(A-12*D,D)
    ok2 = Fr(3,Dd) <= g-Fr(1,Rd) and Fr(3,Dd) <= g-Fr(1,Hd)
    return dict(A=A,B=B,D=D,q=q,Hd=Hd,Rd=Rd,Dd=Dd,Ed=Ed,etan=etan,etad=etad,alphan=alphan,alphad=alphad,
                N=N,Nt=Nt,Ms=Ms,Mw=Mw,ok=bool(ok and ok2),
                margin=float(((alpha-(Fr(M,Rd)+eta))/Rd)*Ed), eps=1/Ed, r=1/Rd)
out=[]
for k,z in enumerate(Z0):
    if ONLY and k not in ONLY: continue
    t0=time.time()
    s=acb(arb(z['re']),arb(z['im']))
    for _ in range(4):
        h=arb(10)**-30
        v=Zf(s); dv=(Zf(s+h)-v)/h
        s=s-v/dv
    rho_re=float(s.real.mid()); rho_im=float(s.imag.mid())
    A=int((s.real*D).mid().floor().unique_fmpz()); B=int((s.imag*D).mid().floor().unique_fmpz())
    absa=float(abs(dv).mid())
    g=(A-12*D)/D
    Dd=math.ceil(3.1/g); M=M_of(Dd)
    eps_t=0.01*absa**2/M
    h_t=math.sqrt(2*eps_t/M)
    Hd=divisor_at_least(1/h_t)
    # choose Nt
    best=None
    for Nt in (30,100,170):   # 170 only reached if 30 and 100 fail (zero #17)
        if 95*6/(25*Nt**5) > eps_t/4 and Nt==30: continue
        # choose N by EM error estimate, then search upward
        Mw=int(abs(complex(rho_re-11,rho_im)))+2
        N=max(Nt,50)
        while N<NMAX and 95*1.2*emNumG(Mw)/emDenG(N,0) > eps_t/4: N+=10
        while True:
            c=try_cert(A,B,Dd,Hd,N,Nt)
            if c and c['ok']: best=c; break
            if N>=NMAX: break
            N=min(NMAX,int(N*1.25)+10)
        if best:
            lo=Nt; hi=best['N']
            while hi-lo>10:
                mid=(lo+hi)//2
                c=try_cert(A,B,Dd,Hd,mid,Nt)
                if c and c['ok'] and c['margin']>3: best=c; hi=mid
                else: lo=mid
            break
    rec=dict(k=k,re=rho_re,im=rho_im,absa=absa,Dd=Dd,M=M,eps_t=eps_t,Hd=Hd,cert=best,secs=time.time()-t0)
    out.append(rec)
    print(k, round(rho_re,6), round(rho_im,3), 'Dd',Dd,'M %.2e'%M,'eps_t %.1e'%eps_t, 'N',best and best['N'],'Nt',best and best['Nt'],
          'ok',bool(best), 'margin %.2f'%(best['margin'] if best else -1), 'r %.1e'%(best['r'] if best else 0), '%.1fs'%(time.time()-t0), flush=True)
json.dump(out,open(os.environ.get('M3P_OUT','/mnt/data/xdev-cache/leech-olean/m3p_dryrun.json'),'w'),indent=1)

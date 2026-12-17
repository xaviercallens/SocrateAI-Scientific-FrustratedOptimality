import numpy as np, itertools, math
# q=6: P(s)=1-2^-s-3^-s+3*6^-s ; closure of Re of zeros via Bohr torus: sigma where exists phases with P=0
def has_zero(s):
    a,b=2**-s,3**-s
    th=np.linspace(0,2*np.pi,4001)
    x=a*np.exp(1j*th)
    y=(x-1)/(3*x-1)
    return np.any(np.abs(np.abs(y)-b)<1e-3*b), np.min(np.abs(np.abs(y)-b))
ss=np.linspace(-2,2,4001); zs=[s for s in ss if has_zero(s)[0]]
print("q=6 polynomial 1-2^-s-3^-s+3*6^-s: zero real parts (Bohr closure) within [%.3f, %.3f]"%(min(zs),max(zs)))
print("q=4 polynomial 1-x+2x^2 roots |x|:",np.abs(np.roots([2,-1,1])),"-> sigma=",-np.log2(np.abs(np.roots([2,-1,1]))))
# Honeycomb (nearest-neighbour distance 1): average pair sum vs (1+3^-s)/2 * zeta_A2 (A2 min norm 1)
N=400
def A2_counts(N):
    c={}
    R=int(math.isqrt(4*N))+3
    for m in range(-R,R+1):
        for n in range(-R,R+1):
            v=m*m+m*n+n*n
            if 0<v<=N: c[v]=c.get(v,0)+1
    return c
a2=A2_counts(N)
# honeycomb: A2 lattice (basis 1, w=e^{i pi/3}) with 2-point basis {0, (1+w)/3*...}: use coordinates in C.
w=complex(0.5,math.sqrt(3)/2); a1=math.sqrt(3)*1; # triangular sublattice of honeycomb has spacing sqrt3
L1=math.sqrt(3)*complex(1,0); L2=math.sqrt(3)*w
d=complex(0,1)  # neighbour at distance 1 (A-site to B-site)
pts=[]
R=40
hc={}
for sa in (0,1):
  for m in range(-R,R+1):
    for n in range(-R,R+1):
      for sb in (0,1):
        z=m*L1+n*L2+(sb-sa)*d
        v=round(abs(z)**2,6)
        if 0<v<=N-1e-9: hc[v]=hc.get(v,0)+0.5
pred={}
for v,cnt in a2.items(): pred[v]=pred.get(v,0)+cnt/2
for v,cnt in a2.items():
    if 3*v<=N: pred[3*v]=pred.get(3*v,0)+cnt/2
ok=all(abs(hc.get(float(v),0)-pred.get(v,0))<1e-9 for v in range(1,N))
print("honeycomb Z(s) == (1+3^-s)/2 * zeta_A2(s) up to norm",N,":",ok)
# diamond: fcc (cubic cell 4 -> coords even, sum%4==0) plus coset (1,1,1)
N=600; R=26
cnt={}
for x in range(-R,R+1):
  for y in range(-R,R+1):
    for z in range(-R,R+1):
      v=x*x+y*y+z*z
      if v==0 or v>N: continue
      if x%2==0 and y%2==0 and z%2==0 and (x+y+z)%4==0: cnt[v]=cnt.get(v,0)+1
      if x%2 and y%2 and z%2 and (x+y+z-3)%4==0: cnt[v]=cnt.get(v,0)+1
# normalise so nearest neighbour norm 3 -> 1 : frequencies v/3 ; check multiplicativity of a(n)=cnt[...]
print("diamond: shell norms(×1/3) & counts:",sorted(cnt.items())[:10])
# Dirichlet series in lambda = v (integers): the fcc part lives on v≡0 mod 8? the coset on v≡3 mod 8
print("diamond residues mod 8 present:",sorted({v%8 for v in cnt}))

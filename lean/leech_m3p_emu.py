# lean/leech_m3p_emu.py — exact Python emulation of the Lean ball arithmetic of LeechEncl / LeechZero1 / LeechZeroGen.
import json, math
P=100
def log2(n): return n.bit_length()-1 if n>0 else 0
def ofInt(p,n): return (n<<p,0,0)
def ofFrac(p,a,b,d): return ((a<<p)//d,(b<<p)//d,2)
def add(B,C): return (B[0]+C[0],B[1]+C[1],B[2]+C[2])
def mul(p,B,C):
    return ((B[0]*C[0]-B[1]*C[1])>>p,(B[0]*C[1]+B[1]*C[0])>>p,
            ((abs(B[0])+abs(B[1]))*C[2]+(abs(C[0])+abs(C[1]))*B[2]+B[2]*C[2])//(1<<p)+3)
def divNat(B,m):
    if m==0: return (0,0,3)  # Lean: x/0 = 0, r/0 = 0
    return (B[0]//m,B[1]//m,B[2]//m+3)
FACT=[math.factorial(i) for i in range(80)]
def taylor(p,X,f,m,term,s):
    for _ in range(f):
        s2=add(s,term); t=divNat(mul(p,term,X),m+1); m+=1; term=t; s=s2
    return s
def expSmall(p,N,X):
    T=taylor(p,X,N,0,ofInt(p,1),(0,0,0))
    return (T[0],T[1],T[2]+2*(1<<p)//FACT[N]+1)
def expK(p,B): return log2((abs(B[0])+abs(B[1])+B[2])//(1<<p))+1
def expBall(p,N,B):
    k=expK(p,B); X=divNat(B,1<<k); E=expSmall(p,N,X)
    for _ in range(k): E=mul(p,E,E)
    return E
def logDev(p,n,L,E): return abs(E[0]-n*(1<<p))+abs(E[1])+E[2]
def logOK(p,n,L,E): return 0<n and 2*logDev(p,n,L,E)<=n*(1<<p)
def logBallOf(p,n,L,E): return (L,0,2*logDev(p,n,L,E)//n+1)
def cpowOfLog(p,N,lg,a,b,d): return expBall(p,N,mul(p,lg,ofFrac(p,-a,-b,d)))
_logcache={}
def powsGo(p,Ne,a,b,d,steps):
    acc=[]
    for st in steps:
        if st[0]=='one':
            assert len(acc)==0; acc.append(ofInt(p,1))
        elif st[0]=='prime':
            L=st[1]; n=len(acc)+1
            key=(p,Ne,L,n)
            if key not in _logcache:
                X=expBall(p,Ne,(L,0,0)); assert logOK(p,n,L,X),n
                _logcache[key]=logBallOf(p,n,L,X)
            acc.append(cpowOfLog(p,Ne,_logcache[key],a,b,d))
        else:
            i,j=st[1],st[2]; assert (i+1)*(j+1)==len(acc)+1 and i<len(acc) and j<len(acc)
            acc.append(mul(p,acc[i],acc[j]))
    return acc
def sumB(g,k):
    B=(0,0,0)
    for n in range(1,k+1): B=add(B,g(n))
    return B
def widen(p,B,num,den): return (B[0],B[1],B[2]+num*(1<<p)//den+1)
def neg(p,B): return mul(p,ofInt(p,-1),B)
def invBall(p,a,b,d): return ofFrac(p,d*(a-d),-(d*b),max((a-d)*(a-d)+b*b,0))
def qStep(p,N,W,Q,j): return divNat(mul(p,Q,add(W,ofInt(p,j))),N)
def corrBallN(p,N,W):
    q=[None,divNat(W,N)]
    for j in range(1,9): q.append(qStep(p,N,W,q[j],j))
    return add(add(add(add(divNat(q[1],12),neg(p,divNat(q[3],720))),divNat(q[5],30240)),
               neg(p,divNat(q[7],1209600))),divNat(q[9],47900160))
def emBallN(p,N,a,b,d,g):
    gN=g(N)
    return add(add(add(sumB(g,N-1),mul(p,mul(p,ofInt(p,N),gN),invBall(p,a,b,d))),divNat(gN,2)),
               mul(p,gN,corrBallN(p,N,ofFrac(p,a,b,d))))
def emNumG(M):
    r=1
    for i in range(10): r*=M+i
    return r*5
def emDenG(N,e): return 66*FACT[10]*N**(10+e)*(10+e)
def _tau_table(M=401):
    # coefficients of q prod (1 - q^n)^24, n < M
    c=[0]*M; c[0]=1
    for n in range(1,M):
        for _ in range(24):
            for k in range(M-1,n-1,-1): c[k]-=c[k-n]
    return [0]+[c[n-1] for n in range(1,M)]
TAU=_tau_table()
def zBallN(p,N,Nt,Ms,Mw,a,b,d,g):
    gs=lambda n: divNat(g(n),n**11)
    A=widen(p,emBallN(p,N,a+11*d,b,d,gs),emNumG(Ms),emDenG(N,11))
    B=widen(p,emBallN(p,N,a,b,d,g),emNumG(Mw),emDenG(N,0))
    T=widen(p,sumB(lambda n: mul(p,ofInt(p,TAU[n]),gs(n)),Nt),6,25*Nt**5)
    return mul(p,ofFrac(p,65520,0,691),add(mul(p,A,B),neg(p,T)))
def slopeBallG(Hd,B0,B1): return mul(P,add(B1,neg(P,B0)),ofInt(P,Hd))
# steps
def spf(n):
    k=2
    while k*k<=n:
        if n%k==0: return k
        k+=1
    return n
def make_steps(Nmax):
    from flint import arb, ctx
    ctx.prec=400
    st=[('one',)]
    for n in range(2,Nmax+1):
        q=spf(n)
        if q==n:
            L=(arb(n).log()*arb(2)**P).floor().unique_fmpz()
            st.append(('prime',int(L)))
        else:
            st.append(('comp',q-1,n//q-1))
    return st

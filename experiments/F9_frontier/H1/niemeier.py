"""Niemeier table. Root systems: [L] Niemeier 1973 / Venkov 1978 / Conway-Sloane SPLAG Ch.16 Table 16.1 (book NOT read here);
rows cross-checked against the Wikipedia page 'Niemeier lattice' (fetched 2026-12-14).
[C] checks done here from the standard formulas: rank sum 24, all components share one Coxeter number h,
number of roots = sum |R_i| = 24 h.  h(A_n)=n+1, h(D_n)=2n-2, h(E6,E7,E8)=12,18,30; |A_n|=n(n+1), |D_n|=2n(n-1), |E6,7,8|=72,126,240."""
from fractions import Fraction as Fr
SYSTEMS = ["D24","D16 E8","E8^3","A24","D12^2","A17 E7","D10 E7^2","A15 D9","D8^3","A12^2","A11 D7 E6","E6^4",
           "A9^2 D6","D6^4","A8^3","A7^2 D5^2","A6^4","A5^4 D4","D4^6","A4^6","A3^8","A2^12","A1^24","Leech"]
def comp(s):
    out=[]
    if s=="Leech": return out
    for tok in s.split():
        name,_,m = tok.partition("^"); m=int(m or 1)
        out += [(name[0],int(name[1:]))]*m
    return out
def cox(t,n): return {6:12,7:18,8:30}[n] if t=="E" else (n+1 if t=="A" else 2*n-2)
def nroots(t,n): return {6:72,7:126,8:240}[n] if t=="E" else (n*(n+1) if t=="A" else 2*n*(n-1))
def c_of(h): return Fr(691*24*h-65520,65520)
TABLE=[]
for s in SYSTEMS:
    cs=comp(s)
    if cs:
        assert sum(n for _,n in cs)==24
        hs={cox(t,n) for t,n in cs}; assert len(hs)==1
        h=hs.pop(); N=sum(nroots(t,n) for t,n in cs); assert N==24*h
    else: h=0
    TABLE.append((s,h,c_of(h)))
HVALS=sorted({h for _,h,_ in TABLE})
if __name__=="__main__":
    for s,h,c in sorted(TABLE,key=lambda r:r[1]):
        print(f"{s:12s} h={h:2d} roots={24*h:5d} c={str(c):>14s} = {float(c):+.6f}")
    print(len(TABLE),"lattices;",len(HVALS),"distinct h:",HVALS)
    # sanity of theta = E12 + kappa Delta: a(1)=0 => roots a(2)... coefficient of q^1 is 65520/691 + kappa = 24h
    for h in HVALS: assert Fr(65520,691)*(1+c_of(h))==24*h

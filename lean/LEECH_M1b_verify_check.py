from fractions import Fraction as F
from math import isqrt
N=45
def sig(k,n): return sum(d**k for d in range(1,n+1) if n%d==0)
# tau from q*prod_{m>=1}(1-q^m)^24, truncated at degree N
p=[0]*(N+1); p[0]=1
for m in range(1,N+1):
    for _ in range(24):
        for i in range(N,m-1,-1): p[i]-=p[i-m]
tau=[0]+p[:N]   # tau[n] = coeff of q^n
def a3(n): return 260*(sig(11,n)-sig(5,n))+65520*sum(sig(5,k)*sig(5,n-k) for k in range(1,n))
# independent Leech theta: E12-like check via theta = E4^3 - 720 Delta
E4=[1]+[240*sig(3,n) for n in range(1,N+1)]
def mul(a,b): return [sum(a[i]*b[n-i] for i in range(n+1)) for n in range(N+1)]
th=mul(mul(E4,E4),E4); th=[th[n]-720*tau[n] for n in range(N+1)]
ok=True
for n in range(1,31):
    a=F(a3(n),3)
    ok &= (691*a == 65520*(sig(11,n)-tau[n]))
    ok &= (a==th[n])
print("tau1..3",tau[1:4],"identity+theta n<=30:",ok, "a(2)=",th[2])
verdicts = {"identity+theta": ok}
# M2b constants
want=[0,0,0]+[None]*38
lean_rt={3:81650,4:70711,5:63246,6:57736,7:53453,8:50000,9:47141,10:44722,11:42641,12:40825,13:39224,14:37797,15:36515,16:35356,17:34300,18:33334,19:32445,20:31623,21:30861,22:30152,23:29489,24:28868,25:28285,26:27736,27:27217,28:26727,29:26262,30:25820,31:25401,32:25000,33:24619,34:24254,35:23905,36:23571,37:23250,38:22942,39:22646,40:22361,41:22087}
ok2=True
for n,r in lean_rt.items():
    # r >= 1e5*sqrt(2/n)  <=> r^2*n >= 2e10 ; and minimal
    ok2 &= r*r*n >= 2*10**10 and (r-1)**2*n < 2*10**10
print("rtNum valid & = ceil:",ok2)
verdicts["rtNum"] = ok2
fin=sum(F(a3(n),3)*F(2,n)**13*F(lean_rt[n],10**5) for n in range(3,41))
tail=F(259*2**13*22087,10**5*40)
print("finite",float(fin),"<=178038",fin<=178038,"tail",float(tail),"total",float(178038+tail),"margin",float(196560-178038-tail))
verdicts["finite<=178038"] = bool(fin<=178038)
# a3 table check
tab=[81158837760000,211458710998080,509793285980160,1152490759056000,2460499862446080,5006670270966000,9748893336698880,18290647983731760,33136502450688000,58285319565826080,99639558660096000,166294773820244160,271033693706280960,433067218018344000,678199093620572160,1044566102292804000,1581324352621977600,2360301864109338240,3470524130691072000,5041564935886926720,7227626959687680000,10253661345967319280,14377152692842168320,19975478374604844000,27464114019397386240,37459257538636206000,50609967833265684480,67896699808285857600,90308831953406976000,119368330226709127200]
_a3_tab = tab==[a3(n) for n in range(11,41)]
print("a3 table 11..40 matches:", _a3_tab)
verdicts["a3 table"] = _a3_tab
# a3 n <= 3*259 n^11 sanity (a3_le) for n<=200
_a3_le = all(a3(n)<=777*n**11 for n in range(1,201))
print("a3_le sanity:", _a3_le)
verdicts["a3_le"] = _a3_le
# true value of sum_{n>=3} a(n)(2/n)^13.5 for context
import math
print("true sum at 27/2 (n<=2000, float):", sum(a3(n)/3*(2/n)**13.5 for n in range(3,400)))

# Each line above states a verdict; until now the script printed True or False and exited 0 either
# way, so a check that started failing read as a pass. The numbers and the output are unchanged.
failed = [name for name, v in verdicts.items() if not v]
if failed:
    import sys
    print("FAIL:", ", ".join(failed), file=sys.stderr)
raise SystemExit(1 if failed else 0)

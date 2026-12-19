# independent KS: exact-ish p via Marsaglia-Tsang-Wang? use Monte Carlo + Kolmogorov asymptotic w/o Stephens correction, on 2*distance
import json,math,random,sys
base='/home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F29_harmonic_holdout/'
sys.path.insert(0,base)
rules={'nacl':[(9.0647,0),(9.0647,0)],'col':[(2*math.pi/math.log(2),.5),(2*math.pi/math.log(3),0)],'pent2':[(2*math.pi/math.log(2),.5),(2*math.pi/math.log(5/1),0)]}
def Dn(x):
    x=sorted(x);n=len(x);return max(max((i+1)/n-v,v-i/n) for i,v in enumerate(x))
def asym(n,D):
    l=math.sqrt(n)*D; return min(1,2*sum((-1)**(j-1)*math.exp(-2*j*j*l*l) for j in range(1,200)))
random.seed(1)
def mc(n,D,N=40000):
    return sum(Dn([random.random() for _ in range(n)])>=D for _ in range(N))/N
for m,T,off in [('nacl',2*math.pi/math.log(2),0),('col',2*math.pi/math.log(2),.5),('col',2*math.pi/math.log(3),0),('pent2',2*math.pi/math.log(2),.5),('pent2',2*math.pi/math.log(5),0)]:
    ts=[z[1] for z in json.load(open(base+f'hold_{m}.json'))['zeros']]
    d=[abs((t/T-off)-round(t/T-off)) for t in ts]; D=Dn([2*v for v in d]); n=len(d)
    print(m,'T=%.3f off=%s n=%d mean=%.3f D=%.3f asym_p=%.1e MC_p=%.1e'%(T,off,n,sum(d)/n,D,asym(n,D),mc(n,D,20000)))

"""p05 part 1 (Arb venv): U-gradient enclosures of ulemma.grads at 300 random points (point balls); writes scratch/p05_arb.json"""
import sys, json, random
sys.argv = ['ulemma.py', '3/2', '5/4', '1/20']
exec(open('ulemma.py').read().split("if __name__ == '__main__':")[0])
random.seed(5); out = []
while len(out) < 300:
    X = random.uniform(1, 1.5); Y = random.uniform(1, X)
    if (Y + 1) ** 3 < 2197 / 320 * X * Y: continue
    U = [random.uniform(-0.05, 0.05) for _ in range(3)]
    G = grads(arb(X), arb(Y), [arb(u) for u in U])
    out.append(dict(X=X, Y=Y, U=U, g=[[(float(c.lower()), float(c.upper())) for c in gg] for gg in G]))
json.dump(out, open('scratch/p05_arb.json', 'w'))
print('wrote', len(out), 'points; gradients per point:', len(out[0]['g']))

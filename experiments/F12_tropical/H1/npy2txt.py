import numpy as np, sys
L = np.load(sys.argv[1])
with open(sys.argv[1].replace('.npy', '.txt'), 'w') as f:
    for row in L: f.write(' '.join(float(x).hex() for x in row[:10]) + ' ' + str(int(row[10])) + '\n')

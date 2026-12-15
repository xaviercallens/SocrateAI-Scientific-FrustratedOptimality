"""dump scratch/loc_tree.npz (levels of int32 codes) to scratch/loc_tree.bin for the Arb venv (no numpy there)"""
import numpy as np, sys
z = np.load(sys.argv[1] if len(sys.argv) > 1 else 'scratch/loc_tree.npz'); keys = sorted(z.files, key=lambda k: int(k.split('_')[1]))
with open(sys.argv[2] if len(sys.argv) > 2 else 'scratch/loc_tree.bin', 'wb') as fh:
    np.array([len(keys)], np.int64).tofile(fh)
    for k in keys:
        a = z[k].astype(np.int32); np.array([len(a)], np.int64).tofile(fh); a.tofile(fh)
print(len(keys), 'levels', sum(len(z[k]) for k in keys), 'nodes')

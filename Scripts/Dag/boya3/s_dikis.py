# seam check across all borders + compare against intended data
import numpy as np, sys
from k_ortak import *
d = sys.argv[1] if len(sys.argv) > 1 else B3 + '/_sonraB'
cells = {lab: cell(lab) for lab in INFO}; inv = {c: l for l, c in cells.items()}
w = {lab: Wd(d, INFO[lab]['key'])[:14] for lab in INFO}
worst = 0
for lab, (cx, cy) in cells.items():
    for dx, dy in ((1, 0), (0, 1)):
        nb = inv.get((cx+dx, cy+dy))
        if not nb: continue
        a, b = w[lab], w[nb]
        e = np.abs(a[:, :, 504] - b[:, :, 0]) if dx else np.abs(a[:, 504, :] - b[:, 0, :])
        per = {ALL[k]: int(e[k].max()) for k in range(14) if e[k].max() > 0}
        worst = max(worst, int(e.max()))
        print('%-15s | %-15s  max %3d  %s' % (lab, nb, e.max(), per))
print('WORST', worst)
z = np.load(B3 + '/B_yeni.npz')
for lab in INFO:
    k = INFO[lab]['key']
    if k in z: print('%-15s write check: max |read - intended| = %d' % (lab, np.abs(w[lab] - z[k].astype(np.float32)).max()))

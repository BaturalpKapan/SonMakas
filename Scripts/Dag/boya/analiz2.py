import numpy as np
from yerel_ortak import *
from scipy import ndimage as ndi
wa = W('AgZemin'); ha = H('AgZemin')
gy, gx = np.gradient(ha); slope = np.degrees(np.arctan(np.hypot(gx, gy)))
mount = ha > 0.5
dm = ndi.distance_transform_edt(~mount)  # distance outside mountain
di = ndi.distance_transform_edt(mount)   # distance inside
sd = np.where(mount, di, -dm)            # signed: + inside
L = ['RockyTrail','Yamac','Kaya','Snow','GrayRocks','BrownMud','ForestFloor','LeafyGrass','GrassMedium','GravelOnSoil','DampSand']
idx = [LAYERS.index(l) for l in L]
print('signed dist to mountain edge (m) -> mean raw / frac>0')
print('bin      ' + ' '.join('%11s' % l[:11] for l in L))
for a, b in [(-40,-25),(-25,-15),(-15,-8),(-8,-4),(-4,-1),(-1,1),(1,4),(4,8),(8,15),(15,30),(30,60)]:
    m = (sd >= a) & (sd < b) & (np.arange(505)[None,:] < 400)
    print('%4d..%-4d' % (a, b) + ' '.join('%5.0f/%4.2f' % (wa[i][m].mean(), (wa[i][m] > 0).mean()) for i in idx), m.sum())
print('height bins (mountain)')
for a, b in [(0.5,2),(2,4),(4,8),(8,15),(15,25),(25,32),(32,38),(38,45),(45,60)]:
    m = mount & (ha >= a) & (ha < b)
    print('%4g..%-4g' % (a, b) + ' '.join('%5.0f/%4.2f' % (wa[i][m].mean(), (wa[i][m] > 0).mean()) for i in idx), m.sum())
print('slope bins (mountain, h>3)')
for a, b in [(0,15),(15,25),(25,35),(35,45),(45,55),(55,90)]:
    m = mount & (ha > 3) & (slope >= a) & (slope < b)
    print('%4g..%-4g' % (a, b) + ' '.join('%5.0f/%4.2f' % (wa[i][m].mean(), (wa[i][m] > 0).mean()) for i in idx), m.sum())
# seam column
print('seam col0: rows with mountain', np.nonzero(ha[:,0] > 0.5)[0][[0,-1]] if (ha[:,0]>0.5).any() else None)
for r in range(0, 505, 25):
    print(r, ha[r,0].round(1), {l: int(wa[LAYERS.index(l)][r,0]) for l in LAYERS if wa[LAYERS.index(l)][r,0] > 0})

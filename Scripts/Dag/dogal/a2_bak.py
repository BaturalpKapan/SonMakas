import numpy as np, json
from PIL import Image
from scipy import ndimage as ndi
exec(open('a1_bak.py').read().split("for lab, i in INFO.items()")[0])
GM = L.index('GrassMedium'); GV = L.index('GravelOnSoil')
V3 = 'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/BalastV2/v3'
w = W('Ag_Zemin_2_m1'); e0 = W('Ag_Zemin_2_m1', V3 + '/el0'); e1 = W('Ag_Zemin_2_m1', V3 + '/el1')
d = np.clip(e0[GM] + e1[GM], 0, 255) != w[GM]
print('GM diff px', d.sum(), 'cur where diff: mean', w[GM][d].mean(), 'old', np.clip(e0[GM]+e1[GM],0,255)[d].mean())
# rail centerline dist for 2_-1
rc = json.load(open('C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/BalastV2/rail_centers.json'))
m = np.zeros((N, N), bool); x0, y0 = INFO['Ag_Zemin_2_-1']['x'], INFO['Ag_Zemin_2_-1']['y']
for p in rc['paths']:
    pts = np.array([q[:2] for q in p['points']], float)
    for a, b in zip(pts, pts[1:]):
        n = int(np.hypot(*(b - a)) / 25) + 1
        for t in np.linspace(0, 1, n):
            x, y = a + (b - a) * t; i, j = int(round((x - x0) / 100)), int(round((y - y0) / 100))
            if 0 <= i < N and 0 <= j < N: m[j, i] = True
dist = ndi.distance_transform_edt(~m)
print('diff px dist to rail: max %.1f m, frac within 4m %.3f' % (dist[d].max(), (dist[d] <= 4).mean()))
# other layers diff all
for k in range(14):
    dk = (np.clip(e0[k] + e1[k], 0, 255) != w[k]).sum()
    if dk: print(' layer', L[k], 'diff', dk)

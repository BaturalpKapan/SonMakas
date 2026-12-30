# lake grass boost on GrassMedium (world grid), max(existing, boost)
import numpy as np, json, os
from scipy import ndimage as ndi
from PIL import Image
from k_ortak import *
NW = 4*504 + 1
cells = {lab: cell(lab) for lab in INFO}
sl = lambda c: (slice(c[1]*504, c[1]*504+505), slice(c[0]*504, c[0]*504+505))
cur = np.zeros((NW, NW), np.float32); have = np.zeros((NW, NW), bool)
for lab, c in cells.items():
    cur[sl(c)] = Wd(B3 + '/_sonraB', INFO[lab]['key'])[11]; have[sl(c)] = True
m = np.load(B3 + '/B_maske.npz')
def smooth(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
dwa = ndi.distance_transform_edt(~m['water']); dtr = ndi.distance_transform_edt(~m['track'])
dob = ndi.distance_transform_edt(~m['obj']); dtu = ndi.distance_transform_edt(~m['tun']); dro = ndi.distance_transform_edt(~m['rocks'])
keep = smooth(4, 7, dtr) * smooth(2, 4, dob) * smooth(4, 8, dtu) * (~m['plat']) * smooth(1.0, 2.5, dwa) * smooth(0.4, 1.0, dro)
rng = np.random.default_rng(20261204)
def noise(sig):
    z = ndi.gaussian_filter(rng.standard_normal((NW, NW)), sig); return (z - z.mean())/z.std()
nE, nF = noise(10), noise(2.5)
r0 = 27 + 5*nE                                   # band outer edge 22..32 m, wavy
fade = 1 - smooth(r0, r0 + 36, dwa)              # back to normal by ~58..68 m
band = np.clip(242 + 13*nF, 225, 255)            # near-full, slight texture
boost = band * fade * keep
new = np.maximum(cur, boost); new[m['painted']] = cur[m['painted']]
new = np.clip(np.round(new), 0, 255)
new[(new < 4) & (new != cur)] = 0
new[m['painted']] = cur[m['painted']]
chg = np.abs(new - cur) > 0
print('changed vertices', int(chg.sum()))
for lo, hi in [(2.5, 10), (10, 25), (25, 45), (45, 70), (70, 150)]:
    z = have & (dwa >= lo) & (dwa < hi) & (dtr > 8) & ~m['plat'] & (dob > 5) & (dro > 2)
    print('dist %4.1f-%3d m: before mean %3.0f nz %.2f >127 %.2f | after mean %3.0f nz %.2f >127 %.2f' % (lo, hi, cur[z].mean(), (cur[z]>0).mean(), (cur[z]>127).mean(), new[z].mean(), (new[z]>0).mean(), (new[z]>127).mean()))
print('in water max', new[m['water']].max(), ' <1m max', new[(dwa <= 1)].max(), ' track<4m new>old', int(((new > cur) & (dtr < 4)).sum()), ' on platforms', new[m['plat']].max())
os.makedirs(B3 + '/pngG', exist_ok=True); jobs = []
for lab, c in cells.items():
    if chg[sl(c)].any():
        a = new[sl(c)].astype(np.uint8); p = '%s/pngG/%s__GrassMedium.png' % (B3, INFO[lab]['key'])
        Image.fromarray(np.stack([a]*3, -1)).save(p); jobs.append([lab, 'GrassMedium', 0, p])
        print('affected', lab, int(chg[sl(c)].sum()))
json.dump(jobs, open(B3 + '/yaz_arg.json', 'w'))
np.save(B3 + '/G_yeni.npy', new)
js, is_ = np.nonzero(m['water']); r = (slice(js.min()-120, js.max()+120), slice(is_.min()-120, is_.max()+120))
vis = lambda a: np.stack([a*0.3, a*0.8, a*0.25], -1)
def pv(a):
    im = vis(a[r]); im[m['water'][r]] = [40, 80, 170]; im[m['track'][r]] = [200, 0, 0]; return im.astype(np.uint8)
Image.fromarray(np.concatenate([pv(cur), np.full((pv(cur).shape[0], 6, 3), 255, np.uint8), pv(new)], 1)[::-1]).save(B3 + '/_gol_onceSonra.png')

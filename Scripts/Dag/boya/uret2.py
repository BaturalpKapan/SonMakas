# boya2: widen GrassMedium on flat L3, allow grass up to platform edge. Seam (last 40 cols) + mountain untouched.
import numpy as np, json, os, sys
from scipy import ndimage as ndi
from scipy.spatial import ConvexHull, Delaunay
from PIL import Image
B = 'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya'
D2 = open(B + '/yedek2_yolu.txt').read().strip()
N = 505; GM = 11; X0, Y0 = 25570.0, -75605.86
cur = np.fromfile(D2 + '/L3_weights_u8.bin', np.uint8).reshape(14, N, N)
h = (np.fromfile(D2 + '/L3_height_be16.bin', '>u2').reshape(N, N).astype(np.float32) - 32768) / 128.0
rng = np.random.default_rng(20261202)
def noise(sig, shape=(N, N), pad=60):
    z = rng.standard_normal((shape[0]+2*pad, shape[1]+2*pad))
    z = ndi.gaussian_filter(z, sig)[pad:-pad, pad:-pad]
    return (z - z.mean()) / z.std()
sg = lambda x: 1/(1+np.exp(-x))
def smooth(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
# identical noise sequence to uret.py
n1, n2, n3 = noise(14), noise(4.5), noise(1.6)
s = 0.62*n1 + 0.38*n2 + 0.16*n3; s = (s - s.mean())/s.std()
nA, nB, nC, nD = noise(8), noise(12), noise(5), noise(3)
mount = h > 0.5
sd = np.where(mount, ndi.distance_transform_edt(mount), -ndi.distance_transform_edt(~mount))
gfac = sg(-(sd - 3 + 4*nC)/6) * sg((12 - h)/2)
# masks: track / tunnel from saved npz, objects rebuilt without platforms, platforms separately
mk = np.load(B + '/maskeler.npz'); tr = mk['track'][:, :N]; tu = mk['tun'][:, :N]
v = json.load(open(B + '/vert.json'))
jj, ii = np.mgrid[0:N, 0:N]; P = np.stack([X0 + 100*ii.ravel(), Y0 + 100*jj.ravel()], 1)
def hullmask(labels):
    m = np.zeros((N, N), bool)
    for lab in labels:
        a = np.array(v[lab], float)[:, :2]
        hull = Delaunay(a[ConvexHull(a).vertices])
        lo = a.min(0) - 200; hi = a.max(0) + 200
        sel = (P[:, 0] > lo[0]) & (P[:, 0] < hi[0]) & (P[:, 1] > lo[1]) & (P[:, 1] < hi[1])
        idx = np.nonzero(sel)[0]; f = m.ravel(); f[idx[hull.find_simplex(P[idx]) >= 0]] = True
        i = np.round((a[:, 0] - X0) / 100).astype(int); j = np.round((a[:, 1] - Y0) / 100).astype(int)
        ok = (i >= 0) & (i < N) & (j >= 0) & (j < N); m[j[ok], i[ok]] = True
    return m
plat_l = [k for k in v if k.startswith('P4_Dag_Peron')]
obj_l = [k for k in v if v[k] and not k.startswith(('SPLINE:', 'SM_Halka_', 'SM_Ag_R', 'DAG_', 'P4_Dag_Peron'))]
pl = hullmask(plat_l); ob = hullmask(obj_l)
# platform footprint strictly: vertices inside the hull (shrink the vertex-snapped edge marks by nothing)
dtr = ndi.distance_transform_edt(~tr); dob = ndi.distance_transform_edt(~ob); dtu = ndi.distance_transform_edt(~tu)
dpl = ndi.distance_transform_edt(~pl)
ex = smooth(4, 7, dtr) * smooth(2, 4, dob) * smooth(4, 8, dtu) * (~pl)
col = np.arange(N)[None, :]
BW = 40; editable = (col < N - 1 - BW) & ~mount
fade = (1 - smooth(N - 1 - BW - 24, N - 1 - BW, col)) * (1 - smooth(-6, 0, sd))   # soft stop at seam zone and mountain foot
near = (1 - smooth(5, 11, dpl)) * np.clip(205 + 50*n2, 150, 255)               # dense band around platforms
flat = ~mount & (sd < -30)
c0 = cur[GM].astype(np.float32)
def build(p0, p1):
    t0, t1 = np.percentile(s, p0), np.percentile(s, p1)
    cand = np.maximum(255*smooth(t0, t1, s), near) * gfac * ex
    g = c0 + np.maximum(cand - c0, 0) * fade
    g[pl & editable] = 0
    g = np.where(editable, g, c0)
    g[(g < 4) & editable] = 0
    return np.clip(np.round(g), 0, 255).astype(np.uint8)
def stat(g): return (g[flat] > 0).mean(), (g[flat] > 127).mean()
print('before', stat(cur[GM]))
best = None
for p0 in np.arange(14, 38.1, 1):
    for w in np.arange(18, 31, 1):
        a, b = stat(build(p0, p0 + w)); e = (a - .75)**2 + (b - .62)**2
        if best is None or e < best[0]: best = (e, p0, w, a, b)
print('best', best)
e, p0, w, _, _ = best
g = build(p0, p0 + w)
out = cur.copy(); out[GM] = g
print('after', stat(g))
print('changed only GM:', all((out[k] == cur[k]).all() for k in range(14) if k != GM))
print('seam cols 464..504 unchanged:', (out[:, :, N-1-BW:] == cur[:, :, N-1-BW:]).all(), ' mountain unchanged:', (g[mount] == cur[GM][mount]).all())
print('never decreased outside platform footprint:', (g[~pl] >= cur[GM][~pl]).all())
print('under platform max', g[pl].max(), ' track<4m max new>old:', int(((g > cur[GM]) & (dtr < 4)).sum()))
ring = ~pl & (dpl <= 4) & (dtr >= 7)
print('platform ring 0-4m (off track): before mean %.0f nz %.2f  after mean %.0f nz %.2f  n=%d' % (cur[GM][ring].mean(), (cur[GM][ring] > 0).mean(), g[ring].mean(), (g[ring] > 0).mean(), ring.sum()))
np.save(B + '/L3_boya2.npy', out)
os.makedirs(B + '/png2', exist_ok=True)
Image.fromarray(np.stack([g]*3, -1)).save(B + '/png2/GrassMedium.png')
# preview: old vs new grass around platforms and whole
vis = lambda a: np.stack([a*0.3, a*0.8, a*0.25], -1)
def pv(a):
    im = vis(a.astype(float)); im[tr] = [200, 0, 0]; im[pl] = [230, 230, 230]; im[ob] = [80, 80, 255]; return im.astype(np.uint8)
both = np.concatenate([pv(cur[GM]), np.full((N, 6, 3), 255, np.uint8), pv(g)], 1)
Image.fromarray(both[::-1]).save(B + '/_boya2_onceSonra.png')
js, is_ = np.nonzero(pl); r0, r1, q0, q1 = js.min()-40, js.max()+40, is_.min()-40, is_.max()+40
z = np.concatenate([pv(cur[GM])[r0:r1, q0:q1], np.full((r1-r0, 3, 3), 255, np.uint8), pv(g)[r0:r1, q0:q1]], 1)
Image.fromarray(z[::-1]).resize((z.shape[1]*4, z.shape[0]*4), Image.NEAREST).save(B + '/_boya2_peron.png')

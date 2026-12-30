# Part B generator: world grid (4x4 cells of 505, shared edges), GravelOnSoil base + GrassMedium noise on the 9 unpainted landscapes
import numpy as np, json, os
from scipy import ndimage as ndi
from scipy.spatial import ConvexHull, Delaunay
from PIL import ImageDraw
from PIL import Image
from k_ortak import *
NW = 4*504 + 1; X0W, Y0W = -75230.0, -126010.0
PAINTED = ['Landscape3', 'Ag_Zemin_2_-1']
cells = {lab: cell(lab) for lab in INFO}
sl = lambda c: (slice(c[1]*504, c[1]*504+505), slice(c[0]*504, c[0]*504+505))
LI = {l: i for i, l in enumerate(ALL)}
# ---------- noise: replay uret.py rng for L3, embed into world white noise ----------
rng = np.random.default_rng(20261202); rngW = np.random.default_rng(20261203)
PAD = 60; c3 = cells['Landscape3']
def wnoise(sig):
    zl = rng.standard_normal((N + 2*PAD, N + 2*PAD))
    zw = rngW.standard_normal((NW + 2*PAD, NW + 2*PAD))
    zw[c3[1]*504:c3[1]*504 + N + 2*PAD, c3[0]*504:c3[0]*504 + N + 2*PAD] = zl
    fw = ndi.gaussian_filter(zw, sig)[PAD:-PAD, PAD:-PAD]
    fl = ndi.gaussian_filter(zl, sig)[PAD:-PAD, PAD:-PAD]
    m, s = fl.mean(), fl.std()
    return (fw - m) / s, (fl - m) / s
(n1, l1), (n2, l2), (n3, l3) = wnoise(14), wnoise(4.5), wnoise(1.6)
sW = 0.62*n1 + 0.38*n2 + 0.16*n3; sL = 0.62*l1 + 0.38*l2 + 0.16*l3
mu, sd_ = sL.mean(), sL.std(); sW = (sW - mu)/sd_; sL = (sL - mu)/sd_
print('noise L3 crop max diff vs original field: %.2e' % np.abs(sW[sl(c3)] - sL).max())
T = {p: np.percentile(sL, p) for p in (23, 53, 38, 68)}
def smooth(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
# ---------- world arrays: heights, painted weights ----------
H_W = np.zeros((NW, NW), np.float32); have = np.zeros((NW, NW), bool); painted = np.zeros((NW, NW), bool)
WP = np.zeros((14, NW, NW), np.float32)
for lab, c in cells.items():
    k = INFO[lab]['key']; H_W[sl(c)] = H(k); have[sl(c)] = True
for lab in PAINTED:   # Ag after L3: shared column takes Ag... use L3 value on the shared column instead
    pass
for lab in ['Ag_Zemin_2_-1', 'Landscape3']:
    c = cells[lab]; WP[(slice(None),) + sl(c)] = W(INFO[lab]['key'])[:14]; painted[sl(c)] = True
# ---------- masks ----------
v = json.load(open(B3 + '/vert_hepsi.json'))
J, I = np.mgrid[0:NW, 0:NW]
def toij(a): return np.round((a[:, 0] - X0W)/100).astype(int), np.round((a[:, 1] - Y0W)/100).astype(int)
def mark(m, a):
    i, j = toij(a); ok = (i >= 0) & (i < NW) & (j >= 0) & (j < NW); m[j[ok], i[ok]] = True
def hull(m, a):
    a = a[:, :2]
    try: hp = Delaunay(a[ConvexHull(a).vertices])
    except Exception: mark(m, a); return
    i0, j0 = toij(a.min(0, keepdims=True) - 150); i1, j1 = toij(a.max(0, keepdims=True) + 150)
    i0, j0 = max(i0[0], 0), max(j0[0], 0); i1, j1 = min(i1[0], NW-1), min(j1[0], NW-1)
    if i1 < i0 or j1 < j0: return
    jj, ii = np.mgrid[j0:j1+1, i0:i1+1]
    P = np.stack([X0W + 100*ii.ravel(), Y0W + 100*jj.ravel()], 1)
    m[j0:j1+1, i0:i1+1] |= (hp.find_simplex(P) >= 0).reshape(ii.shape)
    mark(m, a)
track = np.zeros((NW, NW), bool); obj = track.copy(); plat = track.copy(); tun = track.copy(); water = track.copy()
cnt = {}
for key_, pts in v.items():
    a = np.array(pts, float); parts = key_.split('|')
    if parts[0] == 'SPLINE':
        if parts[1] == 'WaterBodyLake':
            lake_poly = a[:, :2]; zw = a[:, 2].mean() / 100.0; continue
        cat = 'track'; mark(track, a)
    else:
        cls, folder, lab = parts
        if cls == 'WaterBodyLake' or 'Nil' in folder: cat = 'skip'
        elif lab.startswith('DAG_'): cat = 'tun'; hull(tun, a)
        elif 'Peron' in lab and 'Binasi' not in lab: cat = 'plat'; hull(plat, a)
        elif lab.startswith(('SM_Halka_', 'SM_Ag_', 'SM_P1_')) or cls == 'Train': cat = 'track'; mark(track, a)
        else: cat = 'obj'; hull(obj, a)
    cnt[cat] = cnt.get(cat, 0) + 1
print('mask actors', cnt, 'water z %.3f m' % zw)
im_ = Image.new('L', (NW, NW), 0)
ImageDraw.Draw(im_).polygon([((x - X0W)/100, (y - Y0W)/100) for x, y in lake_poly], fill=1)
inlake = np.array(im_).astype(bool)
water = (inlake | (H_W < zw)) & have
water &= ndi.binary_dilation(inlake, iterations=30)   # only the lake (ignore tiny dips elsewhere)
ex = json.load(open(B3 + '/extra.json'))
rocks = np.zeros((NW, NW), bool)
for nm, locs in ex['foliage'].items():
    if 'Kaya' in nm: mark(rocks, np.array(locs))
dtr = ndi.distance_transform_edt(~track); dob = ndi.distance_transform_edt(~obj); dtu = ndi.distance_transform_edt(~tun)
dpl = ndi.distance_transform_edt(~plat); dwa = ndi.distance_transform_edt(~water); dro = ndi.distance_transform_edt(~rocks)
keep = smooth(4, 7, dtr) * smooth(2, 4, dob) * smooth(4, 8, dtu) * (~plat) * smooth(1.0, 2.5, dwa) * smooth(0.5, 1.5, dro)
near = (1 - smooth(5, 11, dpl)) * np.clip(205 + 50*n2, 150, 255)
grass = np.maximum.reduce([255*smooth(T[23], T[53], sW), 255*smooth(T[38], T[68], sW), near]) * keep
gravel = np.full((NW, NW), 255.0)
# ---------- blend toward painted landscapes' edge values ----------
dP, (jn, in_) = ndi.distance_transform_edt(~painted, return_indices=True)
A40 = 1 - smooth(0, 40, dP); A12 = 1 - smooth(0, 12, dP)
NEW = np.zeros((14, NW, NW), np.float32)
for k in range(14):
    edge = WP[k][jn, in_]
    if ALL[k] == 'GrassMedium': base, A = grass, A40
    elif ALL[k] == 'GravelOnSoil': base, A = gravel, A40
    else: base, A = 0.0, A12
    NEW[k] = A*edge + (1 - A)*base
NEW[NEW < 4] = 0
NEW = np.clip(np.round(NEW), 0, 255)
NEW[:, painted] = WP[:, painted]
out = {}
for lab, c in cells.items():
    if lab in PAINTED: continue
    out[lab] = NEW[(slice(None),) + sl(c)].astype(np.uint8)
np.savez_compressed(B3 + '/B_yeni.npz', **{INFO[l]['key']: a for l, a in out.items()})
np.savez_compressed(B3 + '/B_maske.npz', track=track, obj=obj, plat=plat, tun=tun, water=water, rocks=rocks, have=have, painted=painted)
# ---------- stats ----------
openm = have & ~painted & (dtr > 10) & (dob > 6) & (dpl > 12) & (dwa > 5) & (dP > 45)
g = NEW[LI['GrassMedium']]
print('open ground grass >0 %.3f  >127 %.3f   (L3 flat ref 0.744 / 0.622)' % ((g[openm] > 0).mean(), (g[openm] > 127).mean()))
print('grass in water max', g[water & ~painted].max(), ' within 1 m of water max', g[(dwa <= 1) & ~painted].max(), ' track<4m max', g[(dtr < 4) & ~painted & (dP > 40)].max(), ' on platforms max', g[plat & ~painted].max(), ' on objects max', g[obj & ~painted & (dP > 40)].max())
for lab in out:
    a = out[lab]
    print('%-16s gravel min %3d  grass nz %.3f >127 %.3f  other layers %s' % (lab, a[LI['GravelOnSoil']].min(), (a[LI['GrassMedium']] > 0).mean(), (a[LI['GrassMedium']] > 127).mean(), {ALL[k]: int((a[k] > 0).sum()) for k in range(14) if ALL[k] not in ('GrassMedium', 'GravelOnSoil') and a[k].any()}))
# ---------- preview ----------
col = np.array([(150,120,80),(110,110,110),(200,180,120),(70,90,30),(170,170,180),(160,110,70),(90,60,30),(130,90,50),(60,160,40),(80,80,90),(90,120,80),(120,200,60),(190,170,150),(255,255,255)], np.float32)
s_ = NEW.sum(0); rgb = np.einsum('lyx,lc->yxc', NEW/np.maximum(s_, 1), col)
rgb[water] = rgb[water]*0.3 + np.array([40, 80, 160])*0.7
rgb[track] = [200, 0, 0]; rgb[plat] = [235, 235, 235]; rgb[obj] = [60, 60, 255]; rgb[~have] = 0
Image.fromarray(rgb[::-1].astype(np.uint8)).save(B3 + '/_B_onizleme.png')
Image.fromarray(rgb[::-1].astype(np.uint8)).resize((1009, 1009)).save(B3 + '/_B_onizleme_k.png')

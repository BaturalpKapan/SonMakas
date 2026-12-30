import numpy as np, json
from yerel_ortak import *
from scipy import ndimage as ndi
rng = np.random.default_rng(20261202)
w3, wa = W('L3'), W('AgZemin'); h3, ha = H('L3'), H('AgZemin')
mk = np.load(B+'/maskeler.npz'); tr = mk['track'][:, :505]; ob = mk['obj'][:, :505]; tu = mk['tun'][:, :505]
def noise(sig, shape=(N, N), pad=60):
    z = rng.standard_normal((shape[0]+2*pad, shape[1]+2*pad))
    z = ndi.gaussian_filter(z, sig)[pad:-pad, pad:-pad]
    return (z - z.mean()) / z.std()
sig = lambda x: 1/(1+np.exp(-x))
def smooth(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
h = h3
gy, gx = np.gradient(h); slope = np.degrees(np.arctan(np.hypot(gx, gy)))
mount = h > 0.5
sd = np.where(mount, ndi.distance_transform_edt(mount), -ndi.distance_transform_edt(~mount))
# ---------- Stage 2: flat grass pattern ----------
n1, n2, n3 = noise(14), noise(4.5), noise(1.6)
s = 0.62*n1 + 0.38*n2 + 0.16*n3; s = (s - s.mean())/s.std()
t0 = np.percentile(s, 38); t1 = np.percentile(s, 68)
grass = 255*smooth(t0, t1, s)
# ---------- Stage 3: mountain rules (fit to Ag_Zemin) ----------
nA, nB, nC, nD = noise(8), noise(12), noise(5), noise(3)
RT = 255*sig((sd + 2 + 5*nA)/3.5)
grav = 255*np.minimum(sig(-(sd - 7 + 5*nB)/5), sig((4.5 - h + 1.5*nC)/1.2))
gfac = sig(-(sd - 3 + 4*nC)/6) * sig((12 - h)/2)
grass = grass*gfac
yam = sig((sd - 6 + 4*nA)/4) * sig((44 - h)/2.5) * np.clip(165 + 85*(0.7*nB + 0.5*nD), 0, 255)
kay_score = 1.0*noise(9) + (h - 40)/9 + (slope - 50)/20
kaya = 255*sig((kay_score - 0.6)*3.0) * mount
snow = 255*sig((h - 43.5 + 7*noise(6))/2.0)
gr_n = noise(3.5)
gray = np.clip((gr_n - 1.3)*350, 0, 255) * smooth(8, 20, slope) * smooth(3, 8, h) * sig((40-h)/3)
mud_n = noise(2.5)
mud = np.clip((mud_n - 1.4)*300, 0, 240) * smooth(-6, -2, sd) * (1 - smooth(2, 6, sd))
ff_n = noise(5)
ff = np.clip(25 + 40*ff_n, 0, 255) * smooth(-6, -1, sd) * (1 - smooth(8, 16, sd)) * (ff_n > -0.6)
leafy = np.clip((noise(4) - 1.0)*40, 0, 60) * smooth(-6, 0, sd) * (1 - smooth(4, 10, sd))
new = np.zeros_like(w3)
L = {l: i for i, l in enumerate(LAYERS)}
new[L['RockyTrail']] = RT * (RT > 6)
new[L['GravelOnSoil']] = grav
new[L['Yamac']] = yam * (yam > 3)
new[L['Kaya']] = kaya * (kaya > 8)
new[L['Snow']] = snow * (snow > 8)
new[L['GrayRocks']] = gray
new[L['BrownMud']] = mud
new[L['ForestFloor']] = ff
new[L['LeafyGrass']] = leafy
# keep the user's existing L3 grass strokes (max), then exclusions
gm = np.maximum(grass, w3[L['GrassMedium']] * gfac)
# ---------- seam blend: reflect Ag columns into L3 over 40 m ----------
BW = 40
agY = wa.copy()
agY[:, :-1, :] = wa[:, :-1, :] + 0.0414*(wa[:, 1:, :] - wa[:, :-1, :])   # Ag sampled at L3 row Y (4.14 cm north)
new[L['GrassMedium']] = gm
d = np.arange(BW+1)
rowm = (np.maximum(h3[:, 504-BW:].max(1), ha[:, :BW].max(1)) > 0.5).astype(float)
rowm = np.clip(ndi.gaussian_filter1d(ndi.maximum_filter1d(rowm, 30), 8), 0, 1)
bwrow = 16 + (BW - 16)*rowm          # 40 m on mountain rows, 16 m on flat rows
A = 1 - smooth(0, 1, d[None, :] / bwrow[:, None])   # (rows, d)
a = A.max(0)
for k in range(14):
    for dd in d:
        c = 504 - dd
        new[k][:, c] = A[:, dd]*agY[k][:, dd] + (1-A[:, dd])*new[k][:, c]
# exclusions for grass (fade to 0 near the seam column so seam stays exact)
dtr = ndi.distance_transform_edt(~tr); dob = ndi.distance_transform_edt(~ob)
ex = smooth(4, 7, dtr) * smooth(2, 4, dob) * smooth(4, 8, ndi.distance_transform_edt(~tu))
seamkeep = np.zeros((N, N)); seamkeep[:, 504-BW:] = a[::-1][None, :] if False else a[np.arange(504, 504-BW-1, -1) - (504-BW)][None, :] * 0
for dd in d: seamkeep[:, 504-dd] = 1 - smooth(0, 8, dd)
ex = ex + (1-ex)*seamkeep
new[L['GrassMedium']] *= ex
new[new < 4] = 0
out = np.clip(np.round(new), 0, 255).astype(np.uint8)
out[:, :, 504] = np.clip(np.round(agY[:, :, 0]), 0, 255).astype(np.uint8)
np.save(B+'/L3_yeni.npy', out)
# --- preview ---
from PIL import Image
col = {'Yamac':(150,120,80),'Kaya':(110,110,110),'DampSand':(200,180,120),'ForestFloor':(70,90,30),'GrayRocks':(170,170,180),'RockyTrail':(160,110,70),'BrownMud':(90,60,30),'FarmSoil':(130,90,50),'LeafyGrass':(60,160,40),'Boulder':(80,80,90),'RockMoss':(90,120,80),'GrassMedium':(120,200,60),'GravelOnSoil':(190,170,150),'Snow':(255,255,255)}
C = np.array([col[l] for l in LAYERS], np.float32)
def prev(w, hh):
    s_ = w.sum(0); wn = w/np.maximum(s_, 1)
    rgb = np.einsum('lyx,lc->yxc', wn, C)
    gy_, gx_ = np.gradient(hh)
    sh = np.clip(0.75 + 0.5*(-gx_*0.7 - gy_*0.7)/np.sqrt(1+gx_**2+gy_**2), 0.3, 1.2)
    return np.clip(rgb*sh[..., None], 0, 255).astype(np.uint8)
img = prev(combined(out.astype(np.float32), wa), combined(h3, ha))
img[combined(tr, mk['track'][:, 504:]) ] = [200, 0, 0]
Image.fromarray(img[::-1]).save(B+'/_onizleme.png')
Image.fromarray(img[::-1][0:300, 330:700]).resize((740, 600), Image.NEAREST).save(B+'/_onizleme_dag.png')
# --- report ---
flat = ~mount & (sd < -30)
g = out[L['GrassMedium']].astype(float)
print('flat grass >0 %.2f  >127 %.2f  ==255 %.2f' % ((g[flat] > 0).mean(), (g[flat] > 127).mean(), (g[flat] >= 250).mean()))
print('grass near track(<4m) max', g[(dtr < 4) & (np.arange(N)[None, :] < 496)].max(), 'n', ((g>0)&(dtr<4)).sum(), ' on objects max', g[ob].max())
for nm in ['RockyTrail','Yamac','Kaya','Snow','GrayRocks','BrownMud','ForestFloor','GrassMedium','GravelOnSoil']:
    i = L[nm]; r = []
    for lo, hi in [(0.5,2),(2,4),(4,8),(8,15),(15,25),(25,32),(32,38),(38,45),(45,70)]:
        m = mount & (h >= lo) & (h < hi) & (np.arange(N)[None, :] < 460)
        r.append('%4.0f/%4.2f' % (out[i][m].mean(), (out[i][m] > 0).mean()) if m.any() else '   -     ')
    print('%-12s' % nm, ' '.join(r))

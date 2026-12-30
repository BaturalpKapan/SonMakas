import numpy as np, json
from PIL import Image, ImageDraw
Fa = np.load('dikis_L3_F_once.npy').astype(np.int64); Fb = np.load('dikis_AgZemin_F_once.npy').astype(np.int64)
Da = np.load('dikis_L3_DAG_once.npy').astype(np.int64); Db = np.load('dikis_AgZemin_dag_once.npy').astype(np.int64)
N = 505; S0 = 504
C = np.concatenate([Fa[:, :505], Fb[:, 1:]], axis=1).astype(float)
C[:, S0] = (Fa[:, 504] + Fb[:, 0]) / 2.0
X = 25570 + 100 * np.arange(C.shape[1]); Y = -75605.863612 + 100 * np.arange(N)
def gauss(a, s):
    R = int(4 * s); k = np.exp(-0.5 * (np.arange(-R, R + 1) / s) ** 2); k /= k.sum()
    p = np.pad(a, ((R, R), (0, 0)), mode='edge'); a = sum(k[i] * p[i:i + a.shape[0]] for i in range(2 * R + 1))
    p = np.pad(a, ((0, 0), (R, R)), mode='edge'); return sum(k[i] * p[:, i:i + a.shape[1]] for i in range(2 * R + 1))
S = gauss(C, 14.0)
def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
dx = np.abs(X - 75970) / 100.0
wx = np.where(dx <= 60, 1 - ss(0, 55, dx), 0)
dY = np.minimum(Y + 52000, -28000 - Y) / 100.0
ty = np.where(dY >= 0, ss(0, 6, dY), 0)
# rail protection
acts = json.load(open('dikis_tmp/band_aktorler.json'))
pts = np.array([q[:2] for a in acts if a['spline'] for q in a['spline']], float)
XX, YY = np.meshgrid(X, Y)
dist = np.full(XX.shape, 1e9)
cols = np.nonzero(wx > 0)[0]; rows = np.nonzero(ty > 0)[0]
sub = (slice(rows[0], rows[-1] + 1), slice(cols[0], cols[-1] + 1))
xs, ys = XX[sub], YY[sub]; dsub = np.full(xs.shape, 1e9)
for p in pts: dsub = np.minimum(dsub, np.hypot(xs - p[0], ys - p[1]))
for a in acts:
    if a['label'].startswith(('SM_Ag_', 'DAG_Tunel', 'SM_Tunel')) or 'Ray' in a['label'] or 'Rail' in a['label']:
        mx, my = a['min'], a['max']
        ddx = np.maximum(0, np.maximum(mx[0] - xs, xs - mx[1])); ddy = np.maximum(0, np.maximum(my[1 - 1 + 1] - ys, ys - my[1]) if False else np.maximum(mx[1] - ys, ys - my[1]))
        dsub = np.minimum(dsub, np.hypot(ddx, ddy))
dist[sub] = dsub
prot = ss(1500, 2500, dist)
w = np.outer(ty, wx) * prot
New = C + w * (S - C)
New = np.where(w > 0, np.round(New), C)
# seam column: must be integer & same; where w==0 the originals must already match
z = (w[:, S0] == 0)
assert (Fa[z, 504] == Fb[z, 0]).all(), 'seam mismatch where w=0'
New[:, S0] = np.round(New[:, S0])
New = New.astype(np.int64)
nA = Fa.copy(); nB = Fb.copy()
nA[:, :505] = New[:, :505]; nB[:, 0] = New[:, S0]; nB[:, 1:] = New[:, 505:]
# unchanged where w==0 (except none)
assert (nA[w[:, :505] == 0] == Fa[w[:, :505] == 0]).all()
wb = np.concatenate([w[:, S0:S0 + 1], w[:, 505:]], axis=1); assert (nB[wb == 0] == Fb[wb == 0]).all()
newDa = Da + (nA - Fa); newDb = Db + (nB - Fb)
assert newDa.min() >= 0 and newDa.max() <= 65535 and newDb.min() >= 0 and newDb.max() <= 65535
assert (nA[:, 504] == nB[:, 0]).all()
m = lambda v: (v - 32768) / 128.0
print('band rows', rows[0], rows[-1], 'cols', cols[0], cols[-1])
print('changed px L3', (nA != Fa).sum(), 'Ag', (nB != Fb).sum())
print('max |change| m', np.abs(m(New) - m(C))[w > 0].max(), 'mean', np.abs(m(New) - m(C))[w > 0].mean())
print('min rail dist of changed px m', dist[(New != np.round(C)) & (w > 0)].min() / 100)
near = dist < 3000
print('near rails (<30m): C>=0 & New<0 count', ((C >= 32768) & (New < 32768) & near).sum())
print('changed px within 15m rails', ((New != C) & (dist < 1500)).sum())
def slope_deg(H):
    gy, gx = np.gradient(m(H.astype(float))); return np.degrees(np.arctan(np.hypot(gx, gy)))
bandmask = np.zeros_like(w, bool); bandmask[sub] = True; bandmask &= np.abs(X - 75970)[None, :] <= 6000
sb = slope_deg(C); sa = slope_deg(New)
print('max slope band deg before', sb[bandmask].max().round(1), 'after', sa[bandmask].max().round(1), 'p99 after', np.percentile(sa[bandmask], 99).round(1))
print('max slope at seam +-3px before', sb[:, S0 - 3:S0 + 4][rows[0]:rows[-1]].max().round(1), 'after', sa[:, S0 - 3:S0 + 4][rows[0]:rows[-1]].max().round(1))
# seam step across col S0 (one-sided differences)
st0 = np.abs(Fb[:, 1] - Fb[:, 0]).max(); 
print('summit in band before/after m', m(C[sub]).max(), m(New[sub]).max())
print('max 2nd diff across X (ridge/cap check) before', np.abs(np.diff(m(C[sub]), 2, axis=1)).max().round(2), 'after', np.abs(np.diff(m(New[sub]).astype(float), 2, axis=1)).max().round(2))
np.save('dikis_tmp/L3_DAG_yeni2.npy', newDa.astype(np.uint16)); np.save('dikis_tmp/AgZemin_dag_yeni2.npy', newDb.astype(np.uint16))
np.save('dikis_tmp/L3_F_hedef2.npy', nA.astype(np.uint16)); np.save('dikis_tmp/AgZemin_F_hedef2.npy', nB.astype(np.uint16))
# write RG pngs + be16 for import
for k, a in [('L3_DAG_yeni2', newDa), ('AgZemin_dag_yeni2', newDb)]:
    rgba = np.zeros((N, N, 4), np.uint8); rgba[..., 0] = a >> 8; rgba[..., 1] = a & 255; rgba[..., 3] = 255
    Image.fromarray(rgba, 'RGBA').save('dikis_tmp/%s_rg.png' % k); open('dikis_tmp/%s.be16' % k, 'wb').write(a.astype('>u2').tobytes())
# hillshade preview
def hs(H):
    Hm = m(H.astype(float)); gy, gx = np.gradient(Hm)
    az, alt = np.radians(315), np.radians(35)
    sl = np.arctan(np.hypot(gx, gy)); asp = np.arctan2(-gx, gy)
    v = np.sin(alt) * np.cos(sl) + np.cos(alt) * np.sin(sl) * np.cos(az - asp)
    return np.clip(v * 255, 0, 255).astype(np.uint8)
r0, r1 = rows[0] - 20, rows[-1] + 20; c0, c1 = S0 - 110, S0 + 110
A1 = hs(C)[r0:r1, c0:c1]; A2 = hs(New)[r0:r1, c0:c1]
sep = np.full((A1.shape[0], 6), 255, np.uint8)
img = Image.fromarray(np.concatenate([A1, sep, A2], 1)).resize(((2 * (c1 - c0) + 6) * 3, (r1 - r0) * 3), Image.NEAREST).convert('RGB')
d = ImageDraw.Draw(img); d.text((10, 10), 'ONCE (orijinal)', fill=(255, 0, 0)); d.text(((c1 - c0 + 6) * 3 + 10, 10), 'SONRA', fill=(255, 0, 0))
for o in [0, (c1 - c0 + 6) * 3]:
    xs_ = o + (S0 - c0) * 3; d.line([(xs_, 0), (xs_, 8)], fill=(255, 0, 0)); d.line([(xs_, img.size[1] - 8), (xs_, img.size[1])], fill=(255, 0, 0))
img.save('dikis2_onizleme.png')
# cross sections
W, Hh = 900, 260; out = Image.new('RGB', (W, Hh * 5), 'white'); d = ImageDraw.Draw(out)
for i, yy in enumerate([-45000, -40500, -38900, -35000, -32000]):
    r = int(round((yy + 75605.863612) / 100)); cc = np.arange(S0 - 80, S0 + 81)
    a_ = m(Fa[r, cc[cc <= 504]].astype(float)); b_ = m(Fb[r, cc[cc >= 504] - 504].astype(float)); n_ = m(New[r, cc].astype(float))
    lo = min(a_.min(), b_.min(), n_.min()) - 2; hi = max(a_.max(), b_.max(), n_.max()) + 2
    px = lambda c: 40 + (c - cc[0]) / 160 * (W - 60); py = lambda v: i * Hh + Hh - 20 - (v - lo) / (hi - lo) * (Hh - 40)
    d.line([(px(S0), i * Hh + 15), (px(S0), i * Hh + Hh - 15)], fill=(200, 200, 200))
    for (vals, ccs, col) in [(a_, cc[cc <= 504], (40, 90, 220)), (b_, cc[cc >= 504], (30, 160, 60)), (n_, cc, (220, 30, 30))]:
        d.line([(px(c), py(v)) for c, v in zip(ccs, vals)], fill=col, width=2)
    d.text((5, i * Hh + 3), 'Y=%d  mavi=L3 orijinal  yesil=AgZemin orijinal  kirmizi=yeni  (X %d..%d m, z %.0f..%.0f m)' % (yy, -80, 80, lo, hi), fill=(0, 0, 0))
out.save('dikis2_kesit.png')
print('DONE')

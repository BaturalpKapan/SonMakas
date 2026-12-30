# dogal: natural GrassMedium for Landscape3, Ag_Zemin_2_-1, Ag_Zemin_2_0 (world grid, seamless).
# blur(current) + warped world-space multi-octave noise, ~83% coverage of open ground (>127), keep-outs,
# mountain/rock left as is, outer tile edges pinned exactly to the neighbouring tiles' values.
import os, json, sys
from o_ortak import *
rc_path = 'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/BalastV2/rail_centers.json'
OUT = 'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/dogal'
TARGET = float(sys.argv[1]) if len(sys.argv) > 1 else 0.83
EDIT = ['Landscape3', 'Ag_Zemin_2_-1', 'Ag_Zemin_2_0']
WL, have = world_layers()
cur = WL[GM].copy()
E = np.zeros((NW, NW), bool)
for lab in EDIT: E[sl(CELLS[lab])] = True
# ---------------- masks ----------------
m = np.load(B3 + '/B_maske.npz')
cl = np.zeros((NW, NW), bool)
for p in json.load(open(rc_path))['paths']:
    pts = np.array([q[:2] for q in p['points']], float)
    for a, b in zip(pts, pts[1:]):
        n = int(np.hypot(*(b - a)) / 25) + 2
        t = np.linspace(0, 1, n)[:, None]; xy = a + (b - a) * t
        i = np.round((xy[:, 0] - X0W) / 100).astype(int); j = np.round((xy[:, 1] - Y0W) / 100).astype(int)
        ok = (i >= 0) & (i < NW) & (j >= 0) & (j < NW); cl[j[ok], i[ok]] = True
dtr = np.minimum(ndi.distance_transform_edt(~m['track']), ndi.distance_transform_edt(~cl))
dob = ndi.distance_transform_edt(~m['obj']); dtu = ndi.distance_transform_edt(~m['tun'])
dwa = ndi.distance_transform_edt(~m['water']); dro = ndi.distance_transform_edt(~m['rocks'])
keep = smooth(4, 7, dtr) * smooth(2, 4, dob) * smooth(4, 8, dtu) * (~m['plat']) * smooth(1.0, 2.5, dwa) * smooth(0.5, 1.5, dro)
rock = sum(WL[L.index(n)] for n in ('Yamac', 'Kaya', 'RockyTrail', 'GrayRocks', 'Snow', 'Boulder'))
core = ndi.gaussian_filter(rock, 1.0) > 40
M = 1 - smooth(0, 4, ndi.distance_transform_edt(~core))          # 1 on mountain/rock, fades out over 4 m
# ---------------- world-space noise (one array over the whole grid -> seamless) ----------------
rng = np.random.default_rng(20261204)
def noise(sig):
    z = ndi.gaussian_filter(rng.standard_normal((NW, NW)), sig, mode='wrap'); return (z - z.mean()) / z.std()
wx, wy = noise(22) * 9.0, noise(22) * 9.0                          # domain warp, ~9 m
nL, nL2, nD, nF = noise(16), noise(9), noise(2.8), noise(1.1)       # ~40-80 m, ~25 m, 5-10 m, fine
J, I = np.mgrid[0:NW, 0:NW].astype(np.float32)
warp = lambda a: ndi.map_coordinates(a, [J + wy, I + wx], order=1, mode='nearest')
nLw, nL2w, nDw = warp(nL), warp(nL2), warp(nD)
base = ndi.gaussian_filter(cur / 255.0, 4.5)                       # old paint, hard round edges gone
v = 0.50 * nLw + 0.25 * nL2w + 0.30 * nDw + 0.10 * nF + 0.6 * (base - base[E].mean())
openm = E & (keep >= 0.999) & (M == 0)
def field(t):
    g = smooth(t - 0.22, t + 0.38, v)
    return 255.0 * g * np.clip(0.90 + 0.08 * nDw, 0.8, 1.0)
lo, hi = -3.0, 3.0
for _ in range(40):
    t = (lo + hi) / 2
    if (field(t)[openm] > 127).mean() > TARGET: lo = t
    else: hi = t
F = field(t) * keep
hard = smooth(4, 7, dtr) * smooth(4, 8, dtu) * (~m['plat'])   # rails/tunnel/platforms apply on the mountain too
new = (M * cur + (1 - M) * F) * hard
# ---------------- pin outer edges to neighbours (screened-Poisson correction, decays ~12 m) ----------------
def tile(k): return W(k)[GM]
fix = np.zeros((NW, NW), bool); val = np.zeros((NW, NW), np.float32)
def pin(js, is_, values): fix[js, is_] = True; val[js, is_] = values
c = CELLS['Landscape3']; r0, c0 = c[1] * 504, c[0] * 504
pin(slice(r0, r0 + 505), c0, cur[r0:r0 + 505, c0])                      # west: Landscape (equal now)
pin(r0 + 504, slice(c0, c0 + 505), cur[r0 + 504, c0:c0 + 505])          # north: Landscape4 (equal now)
pin(r0, slice(c0, c0 + 505), tile('DagCevresi_03_01')[-1])              # south
c = CELLS['Ag_Zemin_2_-1']; r0, c0 = c[1] * 504, c[0] * 504
pin(r0, slice(c0, c0 + 505), tile('DagCevresi_04_01')[-1])              # south
pin(slice(r0, r0 + 505), c0 + 504, tile('DagCevresi_05_02')[:, 0])      # east
c = CELLS['Ag_Zemin_2_0']; r0, c0 = c[1] * 504, c[0] * 504
pin(slice(r0, r0 + 505), c0, cur[r0:r0 + 505, c0])                      # west: Landscape4 (equal now)
pin(r0 + 504, slice(c0, c0 + 505), tile('DagCevresi_04_04')[0])         # north
pin(slice(r0, r0 + 505), c0 + 504, tile('DagCevresi_05_03')[:, 0])      # east
delta = np.where(fix, val - new, 0).astype(np.float32)
C = delta.copy(); k2 = 1.0 / 12.0 ** 2
inner = E & ~fix
for _ in range(2500):
    s = np.zeros_like(C)
    s[1:] += C[:-1]; s[:-1] += C[1:]; s[:, 1:] += C[:, :-1]; s[:, :-1] += C[:, 1:]
    C = np.where(inner, s / (4 + k2), np.where(fix, delta, 0))
new = new + C * np.where(fix, 1.0, np.maximum(keep * (1 - M) * hard, (C < 0)))  # never add grass into keep-outs/mountain
new = np.clip(np.round(new), 0, 255)
new[fix] = val[fix]
new[~E] = cur[~E]
# ---------------- report + outputs ----------------
print('threshold %.3f  target %.2f' % (t, TARGET))
for lab in EDIT:
    s_ = sl(CELLS[lab]); o_ = openm[s_]
    print('%-14s tile >127: %.3f -> %.3f   >0: %.3f -> %.3f   open ground >127: %.3f -> %.3f' % (lab,
          (cur[s_] > 127).mean(), (new[s_] > 127).mean(), (cur[s_] > 0).mean(), (new[s_] > 0).mean(), (cur[s_][o_] > 127).mean(), (new[s_][o_] > 127).mean()))
print('mountain px changed:', int(((np.abs(new - cur) > 0) & (M >= 0.999) & E & ~fix).sum()), ' of which rail/tunnel keep-out:', int(((np.abs(new - cur) > 0) & (M >= 0.999) & E & ~fix & (hard < 1)).sum()))
print('max grass within 3.3 m of rail centre (edited):', new[E & (ndi.distance_transform_edt(~cl) <= 3.3)].max() if (E & (ndi.distance_transform_edt(~cl) <= 3.3)).any() else '-',
      ' within 4 m of track/cl:', new[E & (dtr < 4) & ~fix].max(), ' tunnel<4m:', new[E & (dtu < 4) & ~fix].max(), ' platforms:', new[E & m['plat']].max())
jobs = []
os.makedirs(OUT + '/png', exist_ok=True)
for lab in EDIT:
    a = new[sl(CELLS[lab])].astype(np.uint8); k = INFO[lab]['key']
    p = '%s/png/%s__GrassMedium.png' % (OUT, k); Image.fromarray(np.stack([a] * 3, -1)).save(p)
    if lab == 'Ag_Zemin_2_-1':
        z = np.zeros_like(a); pz = '%s/png/%s__GrassMedium_sifir.png' % (OUT, k); Image.fromarray(np.stack([z] * 3, -1)).save(pz)
        jobs += [[lab, 'GrassMedium', 0, pz], [lab, 'GrassMedium', 1, p]]
    else:
        jobs.append([lab, 'GrassMedium', 0, p])
json.dump(jobs, open(OUT + '/yaz_arg.json', 'w'), indent=1)
np.save(OUT + '/G_yeni.npy', new[np.ix_(range(504, 1513), range(1008, 2017))])
r = (slice(504, 1513), slice(1008, 2017))
def pv(a):
    im = np.stack([a * 0.25 + 40, a * 0.7 + 40, a * 0.2 + 30], -1)
    im[m['track'] | cl] = (200, 0, 0); im[m['tun']] = (60, 120, 255)
    return im[r][::-1].clip(0, 255).astype(np.uint8)
Image.fromarray(np.concatenate([pv(cur), np.full((1009, 8, 3), 255, np.uint8), pv(new)], 1)).save(OUT + '/_onceSonra.png')

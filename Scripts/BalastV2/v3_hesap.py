"""v3 hesap (sistem Python): merkez hatlari, bant maskesi, edit layer analizi.
Kullanim: python v3_hesap.py maske | analiz
"""
import json, math, sys, pathlib
import numpy as np
from PIL import Image
W = pathlib.Path(__file__).parent; V = W / 'v3'
N = 505
LAYERS = ['Yamac', 'Kaya', 'DampSand', 'ForestFloor', 'GrayRocks', 'RockyTrail', 'BrownMud', 'FarmSoil', 'LeafyGrass', 'Boulder', 'RockMoss', 'GrassMedium', 'GravelOnSoil', 'Snow']
LOC = {'Landscape': (-24830.0, -75612.03), 'Landscape2': (-24830.0, -25210.0), 'Landscape3': (25570.0, -75605.86), 'Landscape4': (25570.0, -25210.0),
       'Ag_Zemin_-1_-1': (-75230.0, -75610.0), 'Ag_Zemin_-1_0': (-75230.0, -25210.0), 'Ag_Zemin_0_-2': (-24830.0, -126010.0), 'Ag_Zemin_0_1': (-24830.0, 25190.0),
       'Ag_Zemin_1_1': (25570.0, 25190.0), 'Ag_Zemin_2_-1': (75960.0, -75605.0), 'Ag_Zemin_2_0': (75970.0, -25210.0)}
MULTI = ['Landscape', 'Ag_Zemin_-1_-1', 'Ag_Zemin_0_-2', 'Ag_Zemin_2_-1']
R_IC, R_DIS = 210.0, 330.0
def key(l): return l.replace('-', 'm')

# ---- balast_v2.py bolum 1 (ayni mantik), 100 cm ornekleme ----
def centerlines(step=100.0):
    plan = json.loads((W / 'rail_centers.json').read_text())
    paths = [{'name': p['name'], 'pts': [tuple(x[:2]) for x in p['points']]} for p in plan['paths'] if len(p['points']) >= 2]
    def dist(a, b): return math.hypot(a[0] - b[0], a[1] - b[1])
    def unit(a, b):
        d = dist(a, b) or 1.0; return ((b[0] - a[0]) / d, (b[1] - a[1]) / d)
    def try_join(chain, others):
        for k, o in enumerate(others):
            for rev in (False, True):
                q = o['pts'][::-1] if rev else o['pts']
                if dist(chain[-1], q[0]) < 150:
                    d1 = unit(chain[-2], chain[-1]); d2 = unit(q[0], q[1])
                    if d1[0] * d2[0] + d1[1] * d2[1] > 0.97: return k, q
        return None, None
    pool = paths[:]; chains = []
    while pool:
        c = pool.pop(0); pts = list(c['pts']); names = [c['name']]
        for _ in range(2):
            while True:
                k, q = try_join(pts, pool)
                if k is None: break
                names.append(pool[k]['name']); pool.pop(k)
                while q and dist(pts[-1], q[0]) < 60: q = q[1:]
                pts += q
            pts.reverse()
        chains.append({'names': names, 'pts': pts})
    def smooth(pts, r=2):
        if len(pts) < 2 * r + 2: return pts
        out = [pts[0]]
        for i in range(1, len(pts) - 1):
            a = max(0, i - r); b = min(len(pts), i + r + 1)
            out.append((sum(p[0] for p in pts[a:b]) / (b - a), sum(p[1] for p in pts[a:b]) / (b - a)))
        out.append(pts[-1]); return out
    def resample(pts, step):
        cum = [0.0]
        for a, b in zip(pts, pts[1:]): cum.append(cum[-1] + dist(a, b))
        L = cum[-1]; n = max(1, int(round(L / step))); out = []; j = 0
        for i in range(n + 1):
            s = L * i / n
            while j < len(cum) - 2 and cum[j + 1] < s: j += 1
            t = 0 if cum[j + 1] == cum[j] else (s - cum[j]) / (cum[j + 1] - cum[j])
            a, b = pts[j], pts[j + 1]; out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        return out, L
    lines = []
    for c in chains:
        pts, L = resample(smooth(c['pts']), step)
        if L >= 50: lines.append(np.array(pts))
    return lines, chains

def seg_dist(gx, gy, lines, cut):
    """gx, gy: vertex world coords (N,N). min distance to polylines, only segments within cut."""
    d = np.full(gx.shape, 1e9, np.float64)
    x0, y0, x1, y1 = gx.min() - cut, gy.min() - cut, gx.max() + cut, gy.max() + cut
    for P in lines:
        A = P[:-1]; B = P[1:]
        keep = (np.maximum(A[:, 0], B[:, 0]) >= x0) & (np.minimum(A[:, 0], B[:, 0]) <= x1) & (np.maximum(A[:, 1], B[:, 1]) >= y0) & (np.minimum(A[:, 1], B[:, 1]) <= y1)
        for a, b in zip(A[keep], B[keep]):
            # local window
            i0 = int(max(0, math.floor((min(a[0], b[0]) - cut - gx[0, 0]) / 100))); i1 = int(min(N, math.ceil((max(a[0], b[0]) + cut - gx[0, 0]) / 100) + 1))
            j0 = int(max(0, math.floor((min(a[1], b[1]) - cut - gy[0, 0]) / 100))); j1 = int(min(N, math.ceil((max(a[1], b[1]) + cut - gy[0, 0]) / 100) + 1))
            if i0 >= i1 or j0 >= j1: continue
            X = gx[j0:j1, i0:i1]; Y = gy[j0:j1, i0:i1]
            ab = b - a; L2 = ab @ ab or 1.0
            t = np.clip(((X - a[0]) * ab[0] + (Y - a[1]) * ab[1]) / L2, 0, 1)
            dd = np.hypot(X - (a[0] + t * ab[0]), Y - (a[1] + t * ab[1]))
            d[j0:j1, i0:i1] = np.minimum(d[j0:j1, i0:i1], dd)
    return d

def grid(lab):
    ox, oy = LOC[lab]; i = np.arange(N)
    return np.meshgrid(ox + i * 100.0, oy + i * 100.0)   # row j = y, col i = x

def mask_from_d(d):
    t = np.clip((R_DIS - d) / (R_DIS - R_IC), 0, 1)
    return t * t * (3 - 2 * t)

def load_w(d, lab):
    ch = []
    for b in range(4):
        a = np.array(Image.open(d / ('%s_w%d.png' % (key(lab), b))))
        ch += [a[..., c] for c in range(4)]
    return np.stack(ch[:14]).astype(np.int32)

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'maske':
        lines, chains = centerlines()
        print('CHAINS', len(chains), 'lines', len(lines), 'pts', sum(len(l) for l in lines))
        np.savez_compressed(V / 'lines.npz', *lines)
        for lab in LOC:
            gx, gy = grid(lab)
            d = seg_dist(gx, gy, lines, 500)
            np.save(V / ('d_%s.npy' % key(lab)), d.astype(np.float32))
            m = mask_from_d(d)
            print('MASK', lab, 'full', int((m >= 1).sum()), 'partial', int(((m > 0) & (m < 1)).sum()))
    elif cmd == 'analiz':
        for lab in LOC:
            d = np.load(V / ('d_%s.npy' % key(lab))); m = mask_from_d(d)
            w = load_w(V / 'once', lab)
            band = m > 0
            s = {LAYERS[k]: (int((w[k][band] > 0).sum()), int(w[k][band].max()) if band.any() else 0) for k in range(14) if band.any() and w[k][band].max() > 0}
            print('BAND', lab, int(band.sum()), s)
            if lab in MULTI:
                e0 = load_w(V / 'el0', lab); e1 = load_w(V / 'el1', lab)
                for k in range(14):
                    a0 = int((e0[k] > 0).sum()); a1 = int((e1[k] > 0).sum())
                    if a1 or (e0[k] != w[k]).any():
                        print('  EL', lab, LAYERS[k], 'el0_nz', a0, 'el1_nz', a1, 'el1_in_band', int((e1[k][band] > 0).sum()),
                              'merged==el0', bool((e0[k] == w[k]).all()), 'merged==clip(el0+el1)', bool((np.clip(e0[k] + e1[k], 0, 255) == w[k]).all()))

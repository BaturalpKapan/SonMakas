import numpy as np, json
from scipy import ndimage as ndi
D = 'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Saved/DagYedek/boya_20261202_155250'
B = 'C:/Users/TR/Desktop/UnrealProjects/SonMakas/Scripts/Dag/boya'
LAYERS = ['Yamac','Kaya','DampSand','ForestFloor','GrayRocks','RockyTrail','BrownMud','FarmSoil','LeafyGrass','Boulder','RockMoss','GrassMedium','GravelOnSoil','Snow']
N = 505
def W(k): return np.fromfile(f'{D}/{k}_weights_u8.bin', np.uint8).reshape(14, N, N).astype(np.float32)
def H(k): return (np.fromfile(f'{D}/{k}_height_be16.bin', '>u2').reshape(N, N).astype(np.float32) - 32768) / 128.0  # metres
X0, Y0 = 25570.0, -75605.86   # combined grid origin (L3), cm
def combined(a3, ag):  # (...,505,505) x2 -> (...,505,1009)
    return np.concatenate([a3, ag[..., :, 1:]], axis=-1)
def masks():
    v = json.load(open(f'{B}/vert.json'))
    from scipy.spatial import ConvexHull, Delaunay
    NX = 1009
    track = np.zeros((N, NX), bool); obj = np.zeros((N, NX), bool); tun = np.zeros((N, NX), bool)
    jj, ii = np.mgrid[0:N, 0:NX]
    P = np.stack([X0 + 100*ii.ravel(), Y0 + 100*jj.ravel()], 1)
    for lab, pts in v.items():
        if not pts: continue
        a = np.array(pts, float)[:, :2]
        if lab.startswith('SPLINE:'):
            if any(s in lab for s in ('WaterBody', 'CameraRig')): continue
            tgt = track
        elif lab.startswith('SM_Halka_') or lab.startswith('SM_Ag_R'):
            tgt = track
        elif lab.startswith('DAG_'):
            tgt = tun
        else:
            tgt = obj
        if tgt is track:
            i = np.round((a[:, 0] - X0) / 100).astype(int); j = np.round((a[:, 1] - Y0) / 100).astype(int)
            ok = (i >= 0) & (i < NX) & (j >= 0) & (j < N); track[j[ok], i[ok]] = True
        else:
            try:
                hull = Delaunay(a[ConvexHull(a).vertices])
            except Exception: continue
            lo = a.min(0) - 200; hi = a.max(0) + 200
            sel = (P[:, 0] > lo[0]) & (P[:, 0] < hi[0]) & (P[:, 1] > lo[1]) & (P[:, 1] < hi[1])
            idx = np.nonzero(sel)[0]
            inside = hull.find_simplex(P[idx]) >= 0
            f = tgt.ravel(); f[idx[inside]] = True
            # make sure tiny objects mark at least their nearest vertex
            i = np.round((a[:, 0] - X0) / 100).astype(int); j = np.round((a[:, 1] - Y0) / 100).astype(int)
            ok = (i >= 0) & (i < NX) & (j >= 0) & (j < N); tgt[j[ok], i[ok]] = True
    return track, obj, tun

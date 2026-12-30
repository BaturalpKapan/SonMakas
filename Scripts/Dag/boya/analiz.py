import numpy as np, json
from yerel_ortak import *
from scipy import ndimage as ndi
wa = W('AgZemin'); ha = H('AgZemin')
mk = np.load(B+'/maskeler.npz'); tr = mk['track'][:, 504:]; tu = mk['tun'][:, 504:]
s = wa.sum(0); wn = wa / np.maximum(s, 1)
gy, gx = np.gradient(ha); slope = np.degrees(np.arctan(np.hypot(gx, gy)))
dtr = ndi.distance_transform_edt(~tr); dtu = ndi.distance_transform_edt(~tu)
mount = ha > 0.5
out = []
P = lambda a, q=(5, 50, 95): np.percentile(a, q).round(1).tolist() if a.size else None
out.append('Ag_Zemin_2_-1 (user-painted) weightmap analysis, 1 vertex = 1 m. Weights are raw 0-255 per layer;')
out.append('layer infos have blend_method NONE, so raw sums are not 255 (5/50/95 pct of sum: %s). The material (LB_WeightBlend) divides by the sum,' % P(s))
out.append('so "visual share" below = raw / sum. Grass density follows raw GrassMedium (LandscapeGrassOutput samples it directly).')
out.append('Mountain = height > 0.5 m: %d vertices, height 0..%.1f m.' % (mount.sum(), ha.max()))
out.append('')
stats = {}
for i, l in enumerate(LAYERS):
    raw = wa[i]
    if raw.max() == 0: continue
    v = wn[i]; dom = v > 0.5
    reg = raw > 0
    # transitions
    g = np.hypot(*np.gradient(v)); trn = (v > 0.1) & (v < 0.9)
    width = (0.8 / np.maximum(g[trn], 1e-3)) if trn.any() else np.array([])
    lab, n = ndi.label(raw > 127)
    sizes = np.bincount(lab.ravel())[1:] if n else np.array([])
    diam = 2 * np.sqrt(sizes / np.pi) if n else np.array([])
    hf = (raw - ndi.gaussian_filter(raw, 3)).std() / max(raw.std(), 1e-3)
    d = dict(n_nonzero=int(reg.sum()), n_dominant=int(dom.sum()), in_mountain_pct=round(100 * (reg & mount).sum() / reg.sum(), 1),
             raw_p50_p90_max=[float(np.percentile(raw[reg], 50)), float(np.percentile(raw[reg], 90)), float(raw.max())],
             frac_255=round(float((raw == 255).sum() / reg.sum()), 2),
             height_m_dom=P(ha[dom]), slope_deg_dom=P(slope[dom]), dist_track_m_dom=P(dtr[dom]), dist_tunnel_m_dom=P(dtu[dom]),
             transition_width_m=P(width, (25, 50, 75)), blob_count=int(n), blob_diam_m=P(diam, (50, 90)) if n else None, highfreq_ratio=round(float(hf), 2))
    stats[l] = d
    out.append('%-12s %s' % (l, json.dumps(d)))
# per height / slope band composition on mountain
out.append('')
out.append('Visual share on mountain by height band (rows) - layers with >3% share:')
bands = [(0.5, 3), (3, 8), (8, 15), (15, 25), (25, 35), (35, 60)]
comp = {}
for a, b in bands:
    m = mount & (ha >= a) & (ha < b)
    if not m.any(): continue
    sh = {l: round(float(wn[i][m].mean()), 3) for i, l in enumerate(LAYERS) if wn[i][m].mean() > 0.03}
    comp['h%g-%g' % (a, b)] = sh
    out.append('  h %4g-%-4g m (%5d v): %s' % (a, b, m.sum(), sh))
out.append('Visual share on mountain by slope band:')
for a, b in [(0, 10), (10, 20), (20, 30), (30, 40), (40, 90)]:
    m = mount & (slope >= a) & (slope < b)
    if not m.any(): continue
    sh = {l: round(float(wn[i][m].mean()), 3) for i, l in enumerate(LAYERS) if wn[i][m].mean() > 0.03}
    comp['s%g-%g' % (a, b)] = sh
    out.append('  s %2g-%-2g deg (%5d v): %s' % (a, b, m.sum(), sh))
flat = ~mount
out.append('Flat ground (h<=0.5): GrassMedium raw>0 on %.0f%%, raw>127 on %.0f%%; GravelOnSoil raw>0 on %.0f%%' % (100*(wa[11][flat] > 0).mean(), 100*(wa[11][flat] > 127).mean(), 100*(wa[12][flat] > 0).mean()))
gm = wa[11]; out.append('GrassMedium raw histogram (flat, nonzero) deciles: %s' % np.percentile(gm[flat & (gm > 0)], range(10, 100, 10)).round().tolist())
out.append('Grass vs track distance: grass raw mean by track distance bins: %s' % [(b, round(float(gm[flat & (dtr >= b) & (dtr < b + 2)].mean()), 1)) for b in range(0, 14, 2)])
json.dump(dict(stats=stats, comp=comp), open(B + '/analiz.json', 'w'), indent=1)
open(B + '/analiz.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('\n'.join(out))

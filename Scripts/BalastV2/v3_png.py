"""Sistem Python: v3 PNG'leri ve is listesi uretir / karsilastirir.
python v3_png.py rt            -> round-trip test PNG'si (Ag_Zemin_2_0 GrassMedium, degismeden)
python v3_png.py rtcmp DIR     -> round-trip karsilastirma
python v3_png.py plan          -> boya isleri (v3/yaz/*.png + yaz_arg.json)
python v3_png.py dogrula DIR   -> once vs DIR karsilastirma
"""
import sys, json, pathlib
import numpy as np
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from v3_hesap import V, LOC, LAYERS, MULTI, key, load_w, mask_from_d
GI = LAYERS.index('GravelOnSoil')
def save(a, p):
    a = a.astype(np.uint8); Image.fromarray(np.dstack([a, a, a, np.full_like(a, 255)]), 'RGBA').save(p)
def heights(d, lab):
    return np.fromfile(d / ('%s_h.bin' % key(lab)), np.uint8).reshape(-1, 2)
cmd = sys.argv[1]
if cmd == 'rt':
    (V / 'rt').mkdir(exist_ok=True)
    w = load_w(V / 'once', 'Ag_Zemin_2_0'); p = V / 'rt' / 'Ag_Zemin_2_0_GrassMedium.png'
    save(w[LAYERS.index('GrassMedium')], p)
    json.dump({'tx': '', 'jobs': [['Ag_Zemin_2_0', 'GrassMedium', 0, str(p).replace('\\', '/')]]}, open(V / 'yaz_arg.json', 'w'))
    print('RT_PNG', p)
elif cmd in ('rtcmp', 'dogrula'):
    D = V / sys.argv[2]
    labs = [l for l in LOC if (D / ('%s_w0.png' % key(l))).exists()]
    for lab in labs:
        a = load_w(V / 'once', lab); b = load_w(D, lab)
        dd = np.load(V / ('d_%s.npy' % key(lab)))
        ch = {LAYERS[k]: int((a[k] != b[k]).sum()) for k in range(14) if (a[k] != b[k]).any()}
        far = int(((a != b).any(0) & (dd > 340)).sum())
        mx = int(np.abs(a - b).max())
        hs = ''
        if (D / ('%s_h.bin' % key(lab))).exists():
            hs = ' height_changed=%d' % int((heights(V / 'once', lab) != heights(D, lab)).any(1).sum())
        print('CMP', lab, 'changed_px', int((a != b).any(0).sum()), 'far_changed(d>340)', far, 'maxdiff', mx, ch, hs)
elif cmd == 'plan':
    out = V / 'yaz'; out.mkdir(exist_ok=True); jobs = []; exp = {}
    for lab in LOC:
        m = mask_from_d(np.load(V / ('d_%s.npy' % key(lab))).astype(np.float64))
        if not (m > 0).any(): continue
        if lab in MULTI:
            src = [(0, load_w(V / 'el0', lab)), (1, load_w(V / 'el1', lab))]
        else:
            src = [(0, load_w(V / 'once', lab))]
        merged_new = None
        for idx, w in src:
            for k in range(14):
                old = w[k]
                if k == GI:
                    new = old if idx != 0 else np.maximum(old, np.round(255 * m).astype(np.int32))
                else:
                    new = np.round(old * (1 - m)).astype(np.int32)
                if (new != old).any():
                    p = out / ('%s_e%d_%s.png' % (key(lab), idx, LAYERS[k]))
                    save(new, p); jobs.append([lab, LAYERS[k], idx, str(p).replace('\\', '/')])
                    print('JOB', lab, 'e%d' % idx, LAYERS[k], 'px', int((new != old).sum()))
    json.dump({'tx': 'Ray alti balast v3', 'jobs': jobs}, open(V / 'yaz_arg.json', 'w'), indent=0)
    print('JOBS', len(jobs))
